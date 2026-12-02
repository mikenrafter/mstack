"""The pre-push gate blocks a push when a test is red (owner, 2026-12-02 retro)."""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HOOK = ROOT / ".githooks" / "pre-push"


def run(test_body):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["git", "init", "-q", d], check=True)
        (Path(d) / "t").mkdir()
        (Path(d) / "t" / "test_x.py").write_text(
            "import unittest\nclass T(unittest.TestCase):\n    def test_x(self):\n        " + test_body + "\n")
        env = dict(os.environ, MSTACK_PREPUSH_TEST_DIRS="t")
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


if __name__ == "__main__":
    unittest.main()
