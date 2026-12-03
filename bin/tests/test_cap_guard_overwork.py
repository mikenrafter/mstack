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

    def write(self, kind, rows, mode="w"):
        events = [{"type": kind,
                   "timestamp": (self.now - datetime.timedelta(seconds=age)).isoformat(),
                   "message": {"content": content}} for age, content in rows]
        with self.transcript.open(mode) as transcript:
            transcript.writelines(json.dumps(event) + "\n" for event in events)

    def projects(self, paths, ages, tool_calls=30):
        self.write("assistant", zip(ages, [
            [{"type": "tool_use", "name": "Read",
              "input": {"file_path": str(self.repos / path / "note")}}]
            for path in paths]))
        self.pad_tool_calls(tool_calls - len(paths))

    def pad_tool_calls(self, count):
        self.write("assistant", [(1, [
            {"type": "tool_use", "name": "Read", "input": {}}
            for _ in range(count)
        ])], mode="a")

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
        # catches: either floor alone, counting expired projects, or a threshold off by one
        for paths, ages, tool_calls in [
            (["alpha", "beta", "delta"], [590, 300, 1], 60),
            (["alpha", "beta", "delta", "gamma"], [660, 300, 100, 1], 31),
            (["alpha", "beta", "delta", "gamma"], [590, 300, 100, 1], 29),
        ]:
            self.projects(paths, ages, tool_calls)
            self.assertIsNone(self.run_guard())
        self.projects(["alpha", "beta", "delta", "gamma"], [590, 300, 100, 1])
        self.assertEqual(self.run_guard(), {"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "additionalContext": "Overwork: 4 projects / 30 interactions in 10 min "
            "(alpha, beta, delta, gamma). Hand one project to its own thread "
            "(ask the owner first) or finish one before starting another.",
        }})

    def bash_row(self, age, command):
        return (age, [{"type": "tool_use", "name": "Bash", "input": {"command": command}}])

    def test_sentence_ending_period_is_not_a_project(self):
        # Why: a path at the end of a prompt sentence names the same project.
        # catches: counting "alpha." as a fourth project beside "alpha"
        self.write("assistant", [self.bash_row(a, "ls " + str(self.repos / p) + tail)
                                 for a, p, tail in [(300, "alpha", "/x"), (200, "beta", "/x"),
                                                    (100, "gamma", "/x"), (1, "alpha", ".")]])
        self.pad_tool_calls(30)
        self.assertIsNone(self.run_guard())

    def test_project_bin_tools_are_not_work_on_the_project(self):
        # Why: running a helper from a project's bin/ is tool use.
        # catches: counting delta when only delta.research/bin/tool ran
        self.write("assistant", [self.bash_row(a, "ls " + str(self.repos / p) + "/x")
                                 for a, p in [(300, "alpha"), (200, "beta"), (100, "gamma")]] +
                   [self.bash_row(1, str(self.repos / "delta.research/bin/boat-run") + " go"),
                    self.bash_row(1, str(self.repos / "delta/bin/tool"))])
        self.pad_tool_calls(30)
        self.assertIsNone(self.run_guard())

    def test_real_third_and_fourth_projects_still_count(self):
        # Why: the fixes must not hide genuine overwork.
        # catches: dropping all punctuated or research paths
        self.write("assistant", [self.bash_row(a, "ls " + str(self.repos / p) + tail)
                                 for a, p, tail in [(300, "alpha", "."), (200, "beta.research", "/notes"),
                                                    (100, "gamma", "/src"), (1, "delta", "/bin2/x")]])
        self.pad_tool_calls(30)
        result = self.run_guard()
        self.assertIn("(alpha, beta, delta, gamma)", result["hookSpecificOutput"]["additionalContext"])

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
            self.pad_tool_calls(29)

        write(command)
        self.assertIsNone(self.run_guard())
        write(command + f"ls {self.repos / 'beta'} {self.repos / 'gamma'} {self.repos / 'delta'}")
        self.assertIn("(alpha, beta, delta, gamma)",
                      self.run_guard()["hookSpecificOutput"]["additionalContext"])

    def test_user_text_messages(self):
        # Why: user-role text contributes once per message, including owner prose.
        # catches: counting tool results, counting text blocks, or counting only wakes
        self.projects(["alpha", "beta", "delta", "gamma"], [4, 3, 2, 1], 28)
        self.write("user", [(1, [
            {"type": "tool_result", "tool_use_id": "test", "content": "Output"},
        ]), (1, [
            {"type": "text", "text": "First part"},
            {"type": "text", "text": "Second part"},
        ])], mode="a")
        self.assertIsNone(self.run_guard())
        self.write("user", [(1, "Go ahead")], mode="a")
        self.assertIn("4 projects / 30 interactions",
                      self.run_guard()["hookSpecificOutput"]["additionalContext"])

    def test_notifications_alone_do_not_warn(self):
        # Why: activity alone cannot meet the project floor.
        # catches: retaining the separate eight-wake trigger
        notices = ["Delegated task Build [completed]", "<task-notification>Build",
                   "[Answer · Q-1]", "[mock-up feedback · Version 1]"] * 2
        self.write("user", [(1, notice) for notice in notices])
        self.assertIsNone(self.run_guard())
        self.projects(["alpha", "beta", "delta", "gamma"], [4, 3, 2, 1], 22)
        self.write("user", [(1, notice) for notice in notices], mode="a")
        self.assertIsNotNone(self.run_guard())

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
