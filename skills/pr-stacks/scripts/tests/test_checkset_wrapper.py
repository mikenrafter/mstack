"""The legacy pr-size entry point delegates policy to checkset."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "pr-size"


class PrSizeWrapper(unittest.TestCase):
    def test_installed_and_missing_checkset(self):
        # why: keep the old script path usable without a second copy of size policy.
        # catches: losing argument boundaries or exit status, or retaining a fallback implementation.
        with tempfile.TemporaryDirectory() as directory:
            command = Path(directory) / "checkset"
            command.write_text("#!" + sys.executable + "\nimport sys\n"
                               "print(repr(sys.argv[1:]))\nprint('size diagnostic', file=sys.stderr)\nsys.exit(7)\n")
            command.chmod(0o755)
            args = [sys.executable, "-I", str(SCRIPT), "check", "--signoff", "two words"]
            env = dict(os.environ, PATH=directory)
            result = subprocess.run(args, env=env, capture_output=True, text=True)
            self.assertEqual((result.returncode, result.stdout, result.stderr),
                             (7, "['pr-size', 'check', '--signoff', 'two words']\n", "size diagnostic\n"))
            command.unlink()
            missing = subprocess.run(args, env=env, capture_output=True, text=True)
            self.assertEqual((missing.returncode, missing.stdout, missing.stderr),
                             (2, "", "checkset is missing; install checkset and put it on PATH\n"))
