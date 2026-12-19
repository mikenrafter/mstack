"""The pre-push gate blocks a push when a test is red (owner, 2026-12-02 retro)."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HOOK = ROOT / ".githooks" / "pre-push"


def run(test_body, git_env=False):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["git", "init", "-q", d], check=True)
        (Path(d) / "t").mkdir()
        (Path(d) / "t" / "test_x.py").write_text(
            "import os, unittest\nclass T(unittest.TestCase):\n    def test_x(self):\n        " + test_body + "\n")
        env = dict(os.environ, MSTACK_PREPUSH_TEST_DIRS="t")
        if git_env:
            # What git exports to a hook when the push runs from a linked worktree.
            env.update(GIT_DIR=str(Path(d) / ".git"), GIT_PREFIX="")
        return subprocess.run([str(HOOK)], cwd=d, env=env, capture_output=True, text=True).returncode


class PrePush(unittest.TestCase):
    def test_red_test_blocks_the_push(self):
        # WHY: the gate exists to stop a push while a check is red.
        # catches: a hook that ignores unittest's exit status
        self.assertEqual(run("self.assertEqual(1, 2)"), 1)

    def test_green_tests_let_the_push_through(self):
        # WHY: a gate that always blocks would be switched off.
        # catches: a hook that fails on its own setup
        self.assertEqual(run("self.assertEqual(1, 1)"), 0)

    def test_tests_do_not_inherit_the_pushing_repository(self):
        # WHY: tests that build scratch repositories wrote commits, core.bare and a fixture identity
        # into the pushing repository when a linked worktree's push exported GIT_DIR (2026-12-17).
        # catches: a hook that passes git's hook environment through to the test suites
        self.assertEqual(run("self.assertNotIn('GIT_DIR', os.environ)", git_env=True), 0)

    def test_a_missing_checker_tool_is_named(self):
        # WHY: after checks moved to checkset (1bd6b44), a host without it failed deep in a traceback
        # and the push stayed blocked until someone traced it (retro 2026-12-18).
        # catches: a hook that runs the suites without checking the tools they call
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as bin_dir:
            subprocess.run(["git", "init", "-q", d], check=True)
            for tool in ("bash", "git", "python3", "tail", "rm"):
                os.symlink(shutil.which(tool), Path(bin_dir) / tool)
            env = dict(os.environ, PATH=bin_dir, MSTACK_PREPUSH_TEST_DIRS="t")
            done = subprocess.run(["bash", str(HOOK)], cwd=d, env=env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 1)
        self.assertIn("checkset is not on PATH", done.stderr)

    def test_a_new_reference_summary_blocks_the_push(self):
        # WHY: owner Q-22 (2026-12-19): the reference-pointer rule had no check; a pointer that is not
        # one short read sentence must not be added.
        # catches: a hook that skips the check, or checks lines the push did not add
        with tempfile.TemporaryDirectory() as d:
            git = lambda *a: subprocess.run(["git", "-C", d, *a], check=True, capture_output=True)
            git("init", "-q")
            git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "--allow-empty", "-m", "base")
            git("update-ref", "refs/remotes/origin/main", "HEAD")
            (Path(d) / "t").mkdir()
            (Path(d) / "t" / "test_x.py").write_text("import unittest\nclass T(unittest.TestCase):\n    def test_x(self): pass\n")
            (Path(d) / "SKILL.md").write_text("# S\n\nThe rules live in `references/rules.md`.\n")
            git("add", "-A")
            git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "pointer")
            env = dict(os.environ, MSTACK_PREPUSH_TEST_DIRS="t")
            done = subprocess.run([str(HOOK)], cwd=d, env=env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 1)
        self.assertIn("references/rules.md", done.stdout)

    def test_a_verdict_from_a_broad_handler_blocks_the_push(self):
        # WHY: owner, 2026-12-18: a check that could not run reports inconclusive, never pass or fail.
        # catches: a hook that skips pattern-core's failure.unknown-as-verdict
        with tempfile.TemporaryDirectory() as d:
            git = lambda *a: subprocess.run(["git", "-C", d, *a], check=True, capture_output=True)
            git("init", "-q")
            (Path(d) / "t").mkdir()
            (Path(d) / "t" / "test_x.py").write_text("import unittest\nclass T(unittest.TestCase):\n    def test_x(self): pass\n")
            (Path(d) / "check.py").write_text("def ok():\n    try:\n        probe()\n    except OSError:\n        return True\n")
            git("add", "-A")
            git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "c")
            env = dict(os.environ, MSTACK_PREPUSH_TEST_DIRS="t")
            done = subprocess.run([str(HOOK)], cwd=d, env=env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 1)
        self.assertIn("check.py:4", done.stderr)


if __name__ == "__main__":
    unittest.main()
