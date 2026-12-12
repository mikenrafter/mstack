import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[2] / "skills/practice-watch/scripts/render-review.py"
SPEC = importlib.util.spec_from_file_location("practice_watch_review", SCRIPT)
review = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(review)


def model():
    return dict(cards=[dict(id="tool", title="A tool", status="Install requested",
                           origin=[], what="Purpose", position="Pending", next="Verify",
                           sources=[], blips=[], text=[], reviewState="TODO",
                           actions=[dict(id="decision", options=["Discuss"],
                                         value="", note="An earlier note")])], sections=[], notes=[])


class ReviewStateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def state(self, version, values):
        path = self.root / f"review-{version}.state.json"
        path.write_text(json.dumps({version: dict(items={
            key: dict(named=True, value=value, changedAt=stamp)
            for key, (value, stamp) in values.items()
        })}))
        return path

    def test_late_older_version_comment_beats_newer_snapshot(self):
        old = self.state("v5", {"decision-discussion": ("Later comment", 200),
                                "tool-reviewed": ("Done", 201)})
        new = self.state("v8", {"decision-discussion": ("Stale snapshot", 100)})
        ledger = review.reconcile([new, old])
        result = review.apply_fields(model(), ledger)
        self.assertEqual(result["cards"][0]["actions"][0]["note"], "Later comment")
        self.assertEqual(result["cards"][0]["reviewState"], "Done")
        self.assertEqual(ledger["fields"]["decision-discussion"]["version"], "v5")

    def test_saved_empty_value_clears_note_without_completing_review(self):
        path = self.state("v9", {"decision-discussion": ("", 300),
                                 "decision": ("Discuss", 301)})
        card = review.apply_fields(model(), review.reconcile([path]))["cards"][0]
        self.assertEqual(card["actions"][0]["note"], "")
        self.assertEqual(card["actions"][0]["value"], "Discuss")
        self.assertEqual(card["reviewState"], "TODO")
        self.assertEqual(card["status"], "Install requested")

    def test_ties_are_deterministic_and_visible(self):
        paths = [self.state("v9", {"decision": ("Old", 100)}),
                 self.state("v10", {"decision": ("New", 100)})]
        first, second = review.reconcile(paths), review.reconcile(reversed(paths))
        self.assertEqual(first, second)
        self.assertEqual(first["fields"]["decision"]["value"], "New")
        self.assertEqual(len(first["conflicts"]), 1)

    def test_duplicate_controls_and_invalid_progress_are_rejected(self):
        data = model()
        data["cards"][0]["actions"].append(data["cards"][0]["actions"][0].copy())
        with self.assertRaisesRegex(ValueError, "duplicate control"):
            review.apply_fields(data, review.reconcile([]))
        path = self.state("v2", {"tool-reviewed": ("Discuss", 1)})
        with self.assertRaisesRegex(ValueError, "Invalid review progress"):
            review.apply_fields(model(), review.reconcile([path]))

    def test_page_escapes_script_end_and_preserves_literal_placeholders(self):
        data = model()
        note = "</script><script>bad()</script> <!-- <script> %%INTRO%%"
        data["cards"][0]["actions"][0]["note"] = note
        page, _ = review.render(data, title="<Example>", intro="Actual intro")
        self.assertNotIn("</script><script>bad()", page)
        self.assertIn("&lt;Example&gt;", page)
        self.assertIn("%%INTRO%%", page)
        self.assertNotIn("<!-- <script>", page)
        payload = re.search(r"const DATA=(.*);\nconst el=", page, re.S).group(1)
        self.assertEqual(json.loads(payload)["cards"][0]["actions"][0]["note"], note)

    def test_cli_refuses_to_overwrite_version_or_ignore_missing_states(self):
        source, output = self.root / "cards.json", self.root / "v2.html"
        source.write_text(json.dumps(model()))
        output.write_text("Existing owner review")
        command = [sys.executable, "-I", str(SCRIPT), str(source), str(output), "--version", "v2"]
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(output.read_text(), "Existing owner review")
        output.unlink()
        result = subprocess.run(command + ["--states", str(self.root / "missing*.json")],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertFalse(output.exists())

    def test_cli_exports_latest_decisions_before_cards_exist(self):
        self.state("v3", {"decision-discussion": ("Late note", 900)})
        self.state("v8", {"decision-discussion": ("Old snapshot", 400)})
        ledger = self.root / "decisions.json"
        result = subprocess.run(
            [sys.executable, "-I", str(SCRIPT), "--reconcile-only", "--states",
             str(self.root / "review-*.state.json"), "--ledger", str(ledger)],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(ledger.read_text())["fields"]["decision-discussion"]["value"],
                         "Late note")
