"""Subject emoji survive the CLI, event replay and human-facing projections."""
import io
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
from cli_support import run_cli

SCRIPT = Path(__file__).resolve().parents[1] / "workq"
JAVASCRIPT = shutil.which("node") or shutil.which("bun")


class WorkqEmoji(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.env = {key: value for key, value in os.environ.items()
                    if not key.startswith(("CLAUDE_CODE_SESSION", "WORKQ_", "T3_"))}
        self.env.update(XDG_STATE_HOME=str(self.root), WORKQ_SESSION="emoji-test")

    def cli(self, *args, code=0):
        runner = subprocess.run if self._testMethodName == "test_absent_emoji_keeps_legacy_output_and_json" else run_cli
        result = runner([sys.executable, "-IS", str(SCRIPT), *args],
                                env=self.env, text=True, capture_output=True, timeout=5)
        self.assertEqual(result.returncode, code, result.stderr)
        return result

    def board(self):
        return json.loads(self.cli("board", "--json").stdout)

    def test_add_persists_single_graphemes(self):
        # why: emoji can contain several code points but must survive event replay verbatim.
        # catches: validating emoji with len(value) == 1, or discarding add's emoji.
        emojis = ["🌙", "🛠️", "👍🏽", "🇺🇸", "👩🏽‍💻", "👨‍👩‍👧‍👦", "1️⃣", "👩‍⚕️"]
        for emoji in emojis:
            self.cli("add", "--emoji", emoji, "subject")
        self.assertEqual([item["emoji"] for item in self.board()["items"]], emojis)
        self.assertEqual([item["text"] for item in self.board()["items"]], ["subject"] * 8)

    def test_edit_replaces_emoji_without_changing_other_fields(self):
        # why: edits must replay and preserve the item's identity, text and status.
        # catches: ignoring edit events or rebuilding the item as a new open item.
        self.cli("add", "--emoji", "🌙", "sleep fix")
        self.cli("start", "1")
        before = self.board()["items"][0]
        self.cli("edit", "1", "--emoji", "🛠️")
        self.assertEqual(self.board()["items"], [{**before, "emoji": "🛠️"}])
        self.cli("add", "plain")
        self.cli("edit", "2", "--emoji", "📦")
        self.assertEqual(self.board()["items"][1]["emoji"], "📦")

    def test_list_board_and_done_show_emoji_beside_subject(self):
        # why: every terminal listing, including the next-item hint, shares the subject label.
        # catches: storing the emoji without rendering it, or rendering it beside the number.
        self.cli("add", "first")
        self.cli("add", "--emoji", "🌙", "sleep fix")
        listing = self.cli("list").stdout
        self.assertEqual(re.sub(r"\b\d+s\b", "AGE", listing),
                         "#1 [open AGE] first\n#2 [open AGE] 🌙 sleep fix\n")
        self.assertEqual(re.sub(r"\b\d+s\b", "AGE", self.cli("board").stdout),
                         "2 open · 0 running · 0 done · 0 dropped\n"
                         "#1 [open AGE] first\n#2 [open AGE] 🌙 sleep fix\n")
        self.assertEqual(re.sub(r"\b\d+s\b", "AGE", self.cli("done", "1").stdout),
                         "#2 [open AGE] 🌙 sleep fix\n")

    def test_absent_emoji_keeps_legacy_output_and_json(self):
        # why: pre-existing items must not acquire a new field or extra display whitespace.
        # catches: unconditionally adding an emoji key or separator to every item.
        self.cli("add", "plain subject")
        self.assertEqual(re.sub(r"\b\d+s\b", "AGE", self.cli("list").stdout),
                         "#1 [open AGE] plain subject\n")
        item = self.board()["items"][0]
        self.assertEqual(set(item), {"n", "order", "text", "m", "status", "note", "why", "t"})

    def test_invalid_emoji_rejected_before_add_or_edit_writes(self):
        # why: rejecting malformed input must not partially append or alter an existing item.
        # catches: checking only non-ASCII presence, accepting several graphemes or controls.
        self.cli("add", "--emoji", "🌙", "valid")
        events = self.root / "workq/emoji-test/events.jsonl"
        before = events.read_bytes()
        invalid = ["", "abc", "🌙📦", "🌙 x", " 🌙", "🌙\n", "\u200d", "️", "🌙‍x", "🌙‍",
                   "⌘‍⌘", "♜‍♜", "🌙\u102b"]
        for emoji in invalid:
            with self.subTest(emoji=repr(emoji)):
                for command in (("add", "subject"), ("edit", "1")):
                    result = self.cli(*command, "--emoji", emoji, code=2)
                    self.assertIn("single non-ASCII grapheme", result.stderr)
                    self.assertEqual(events.read_bytes(), before)

    @unittest.skipUnless(JAVASCRIPT or os.environ.get("CI"), "node or bun is required")
    def test_html_board_renders_emoji_beside_subject(self):
        # why: the board has its own JavaScript renderer, separate from item_line.
        # catches: leaving the emoji out of the HTML board's visible subject.
        self.cli("add", "--emoji", "🌙", "sleep <fix>")
        page = self.root / "board.html"
        self.cli("board", "--html", str(page))
        html = page.read_text()
        script = re.search(r'<script id="workq-board">(.*?)</script>', html, re.S)[1]
        result = subprocess.run([JAVASCRIPT or "node", "-e", script + '\nconsole.log(workqBoard.viewHTML('
                                + json.dumps(self.board()) + '));'],
                                text=True, capture_output=True, timeout=5)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('<p class="text">🌙 sleep &lt;fix&gt;</p>', result.stdout)

    def test_t3_panel_projects_emoji_beside_subject(self):
        # why: the T3 panel displays a separate projection rather than item_line.
        # catches: projecting raw text only, hiding the subject emoji in the T3 queue.
        self.cli("add", "--emoji", "🌙", "sleep fix")
        helpers = runpy.run_path(str(SCRIPT))
        with patch.dict(os.environ, self.env, clear=True):
            with helpers["queue_for"]("emoji-test") as queue:
                client = unittest.mock.Mock()
                client.open.side_effect = [io.BytesIO(b'{"version":1,"items":[]}'),
                                           io.BytesIO(b'{}')]
                with patch.dict(os.environ, T3_PANEL_URL="http://localhost:1",
                                T3_THREAD_ID="thread", T3_PANEL_TOKEN="test"), \
                        patch("urllib.request.build_opener", return_value=client):
                    helpers["sync_t3"](queue)
                request = client.open.call_args_list[1].args[0]
                self.assertEqual(json.loads(request.data), {"expectedVersion": 1, "items": [
                    {"id": "wq-1", "text": "🌙 sleep fix", "status": "todo"}]})
