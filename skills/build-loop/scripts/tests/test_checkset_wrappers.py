"""Compatibility commands forward to the separately installed checkset package."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[4]
COMMANDS = {"skills/build-loop/scripts/" + name: command for name, command in (
    ("core-lines", "core-lines"), ("core_lines.py", "core-lines"),
    ("comment-density", "comment-density"), ("structure-scan", "structure-scan"),
    ("phase-name-scan", "phase-name-scan"), ("naming-check", "naming-check"))}


class Wrappers(unittest.TestCase):
    # tq: allow guarded-assert COMMANDS is a nonempty literal table; every wrapper runs.
    def test_forward_arguments_streams_and_status(self):
        # why: wrappers must preserve quoting and exits, with live mstack vocabulary for phase scans.
        # catches: shell splitting, losing exits, or phase scans using the bundled vocabulary.
        with tempfile.TemporaryDirectory() as directory:
            command = Path(directory) / "checkset"
            command.write_text("#!" + sys.executable + "\nimport json,sys\n"
                               "print(json.dumps(sys.argv[1:]))\nprint('diagnostic', file=sys.stderr)\nsys.exit(7)\n")
            command.chmod(0o755)
            for path, check in COMMANDS.items():
                with self.subTest(path=path):
                    args = ["--base", "a b", "--", "$(literal)"]
                    result = subprocess.run([sys.executable, "-I", str(ROOT / path), *args],
                                            env=dict(os.environ, PATH=directory), capture_output=True, text=True)
                    extra = ["--mstack", str(ROOT)] if check == "phase-name-scan" else []
                    self.assertEqual((result.returncode, result.stdout, result.stderr),
                                     (7, json.dumps([check, *extra, *args]) + "\n", "diagnostic\n"))

    # tq: allow guarded-assert COMMANDS is a nonempty literal table; every wrapper runs.
    def test_missing_checkset_exits_with_one_diagnostic(self):
        # why: a missing package must report a tool failure instead of running a stale local copy.
        # catches: silently retaining the old implementation or returning a findings exit.
        with tempfile.TemporaryDirectory() as directory:
            for path in COMMANDS:
                with self.subTest(path=path):
                    result = subprocess.run([sys.executable, "-I", str(ROOT / path), "--help"],
                                            env=dict(os.environ, PATH=directory), capture_output=True, text=True)
                    self.assertEqual((result.returncode, result.stdout, result.stderr),
                                     (2, "", "checkset is missing; install checkset and put it on PATH\n"))
