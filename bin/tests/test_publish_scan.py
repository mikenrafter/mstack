"""Exercise publish-scan against a temporary Git history."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import golden

SCAN = Path(__file__).resolve().parent.parent / "publish-scan"


class PublishScan(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.repo = Path(directory.name) / "repo"
        self.repo.mkdir()
        denylist = self.repo.parent / "denylist"
        denylist.write_text("fixture-private-name\n")
        self.env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                        PUBLISH_DENYLIST=str(denylist), LC_ALL="C")
        self.git("init", "--quiet")
        self.git("config", "user.name", "Fixture Author")
        self.git("config", "user.email", "author@example.org")

        note = self.repo / "note.txt"
        note.write_text("Public note\n")
        self.git("add", "note.txt")
        self.git("commit", "--quiet", "-m", "Add note")
        note.write_text("Public note\nfixture-private-name\n")
        self.git("commit", "--quiet", "-am", "Extend note")
        self.addition = self.git("rev-parse", "--short", "HEAD")
        self.git("rm", "--quiet", "note.txt")
        self.git("commit", "--quiet", "-m", "Remove note")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.repo, env=self.env,
                              text=True, capture_output=True, check=True).stdout.strip()

    def scan(self, base):
        return subprocess.run([str(SCAN), "--repo", str(self.repo), "--base", base],
                              env=self.env, text=True, capture_output=True)

    def test_reports_historical_hit_after_deletion_in_scan_order(self):
        # WHY: CLAIM(history-without-additions); newest-first traversal sees the deletion
        # before the only hit, which is gone from the tip's tree.
        # catches: aborting the history scan when the added-line filter has no matches.
        result = self.scan("HEAD~2")
        self.assertEqual((result.returncode, result.stderr), (1, ""))
        golden.check(self, "publish_scan_historical_hit", result.stdout.removesuffix("\n"),
                     ((self.addition, "<addition>"),))

    def test_deletion_only_range_is_clean(self):
        # WHY: CLAIM(history-without-additions); BASE excludes the addition itself.
        # catches: returning the diff filter's no-match status as a finding.
        result = self.scan("HEAD~1")
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))
