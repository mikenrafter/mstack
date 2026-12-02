import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


GUARD = Path(__file__).resolve().parents[1] / "cap-guard"


class OverworkTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.repos = self.root / "repos"
        self.transcript = self.root / "session.jsonl"
        self.now = datetime.datetime.now(datetime.timezone.utc)
        self.env = {**os.environ, "HOME": str(self.root),
                    "XDG_STATE_HOME": str(self.root / "state"),
                    "OVERWORK_REPOS_ROOT": str(self.repos)}
        self.env.pop("CAP_GUARD_CHECKER", None)

    def write(self, kind, rows):
        events = [{"type": kind,
                   "timestamp": (self.now - datetime.timedelta(seconds=age)).isoformat(),
                   "message": {"content": content}} for age, content in rows]
        self.transcript.write_text("".join(json.dumps(event) + "\n" for event in events))

    def projects(self, paths, ages):
        self.write("assistant", zip(ages, [
            [{"type": "tool_use", "name": "Read",
              "input": {"file_path": str(self.repos / path / "note")}}]
            for path in paths]))

    def run_guard(self, session="test"):
        payload = {"transcript_path": str(self.transcript), "session_id": session,
                   "tool_name": "Read", "tool_input": {}}
        result = subprocess.run([sys.executable, "-I", str(GUARD)], env=self.env,
                                input=json.dumps(payload), capture_output=True,
                                text=True, check=True, timeout=5)
        self.assertEqual(result.stderr, "")
        return json.loads(result.stdout) if result.stdout else None

    def test_four_projects_in_rolling_window(self):
        # Why: require four distinct projects in the past 600 seconds.
        # catches: a lower threshold or counting expired projects
        for paths, ages in [
            (["alpha", "beta", "delta"], [590, 300, 1]),
            (["alpha", "beta", "delta", "gamma"], [660, 300, 100, 1]),
        ]:
            self.projects(paths, ages)
            self.assertIsNone(self.run_guard())
        self.projects(["alpha", "beta", "delta", "gamma"], [590, 300, 100, 1])
        self.assertEqual(self.run_guard(), {"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "additionalContext": "Overwork: 4 projects / 0 wakes in 10 min "
            "(alpha, beta, delta, gamma). Hand one project to its own thread "
            "(ask the owner first) or finish one before starting another.",
        }})

    def test_project_aliases(self):
        # Why: a checkout, its worktrees and research count as one project.
        # catches: counting either suffix as its own project
        paths = ["alpha", "alpha.worktrees", "alpha.research", "beta", "gamma"]
        self.projects(paths, [5, 4, 3, 2, 1])
        self.assertIsNone(self.run_guard())
        self.projects(paths + ["delta"], [6, 5, 4, 3, 2, 1])
        self.assertIn("(alpha, beta, delta, gamma)",
                      self.run_guard()["hookSpecificOutput"]["additionalContext"])

    def test_shell_here_document_mentions_do_not_count(self):
        # Why: paths in the contents of a report do not touch those projects.
        # catches: treating a shell here-document body as shell operands
        command = (f"cd {self.repos / 'alpha'}; cat > report.md <<'EOF'\n"
                   f"See {self.repos / 'beta'} and {self.repos / 'gamma'} and {self.repos / 'delta'}\nEOF\n")

        def write(command):
            self.write("assistant", [(1, [{"type": "tool_use", "name": "Bash",
                "input": {"command": command}}])])

        write(command)
        self.assertIsNone(self.run_guard())
        write(command + f"ls {self.repos / 'beta'} {self.repos / 'gamma'} {self.repos / 'delta'}")
        self.assertIn("(alpha, beta, delta, gamma)",
                      self.run_guard()["hookSpecificOutput"]["additionalContext"])

    def test_wakes(self):
        # Why: count one event per notification and ignore owner prose.
        # catches: counting arbitrary user messages or dropping a notification kind
        notices = ["Delegated task Build [completed]", "<task-notification>Build",
                   "[Answer · Q-1]", "[mock-up feedback · Version 1]"] * 2
        self.write("user", zip(range(8, 0, -1), [
            f"I saw {notice}" for notice in notices]))
        self.assertIsNone(self.run_guard())
        self.write("user", zip(range(7, 0, -1), notices[:-1]))
        self.assertIsNone(self.run_guard())
        self.write("user", zip(range(8, 0, -1), notices))
        self.assertTrue(self.run_guard()["hookSpecificOutput"]["additionalContext"]
                        .startswith("Overwork: 0 projects / 8 wakes in 10 min"))

    def test_rate_limit(self):
        # Why: repeated calls share a cooldown only within the same session.
        # catches: forgetting state or using a global cooldown
        self.projects(["alpha", "beta", "delta", "gamma"], [4, 3, 2, 1])
        self.assertIsNotNone(self.run_guard())
        self.assertIsNone(self.run_guard())
        self.assertIsNotNone(self.run_guard(session="other"))

    def test_unavailable_transcript(self):
        # Why: a missing or oversized transcript must leave the hook silent.
        # catches: reading a transcript beyond the hook's existing size budget
        self.assertIsNone(self.run_guard())
        self.projects(["alpha", "beta", "delta", "gamma"], [4, 3, 2, 1])
        with self.transcript.open("ab") as stream:
            stream.truncate(81 * 1024 * 1024)
        self.assertIsNone(self.run_guard())
        self.projects(["alpha", "beta", "delta", "gamma"], [4, 3, 2, 1])
        self.assertIsNotNone(self.run_guard())
