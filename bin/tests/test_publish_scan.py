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

    def test_default_scans_only_what_the_upstream_lacks(self):
        # WHY: a whole-tree scan of mstack repeated the same long-public hits on every push, and agents
        # learned to wave them through by hand (owner, 2026-12-19).
        # catches: dropping the upstream default, or a default that hides hits the push adds
        (self.repo / "old.txt").write_text("fixture-private-name\n")
        self.git("add", "old.txt")
        self.git("commit", "--quiet", "-m", "Old public hit")
        self.git("remote", "add", "origin", str(self.repo))
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.git("branch", "--set-upstream-to", "origin/main")
        run = lambda *a: subprocess.run([str(SCAN), "--repo", str(self.repo), *a], env=self.env,
                                        text=True, capture_output=True)
        self.assertEqual(run().returncode, 0)
        self.assertIn("scanning @{upstream}..HEAD", run().stderr)
        self.assertIn("old.txt", run("--all").stdout)
        (self.repo / "new.txt").write_text("fixture-private-name\n")
        self.git("add", "new.txt")
        self.git("commit", "--quiet", "-m", "New hit")
        changed = run()
        self.assertEqual(changed.returncode, 1)
        self.assertIn("diff", changed.stdout)
        self.assertNotIn("old.txt", changed.stdout)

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


class Attribution(unittest.TestCase):
    """Owner, 2026-12-02: no AI co-author trailers, one git identity; checked at the publish boundary."""

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.repo = Path(directory.name) / "repo"
        self.repo.mkdir()
        self.env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                        PUBLISH_DENYLIST=os.devnull, LC_ALL="C",
                        PUBLISH_IDENTITY="Fixture Author <author@example.org>")
        self.git("init", "--quiet")
        self.git("config", "user.name", "Fixture Author")
        self.git("config", "user.email", "author@example.org")
        self.commit("Base")

    def git(self, *args, env=None):
        return subprocess.run(["git", *args], cwd=self.repo, env=env or self.env,
                              text=True, capture_output=True, check=True).stdout.strip()

    def commit(self, message, name=None):
        env = dict(self.env)
        if name:
            env.update(GIT_AUTHOR_NAME=name, GIT_AUTHOR_EMAIL="other@example.org",
                       GIT_COMMITTER_NAME=name, GIT_COMMITTER_EMAIL="other@example.org")
        self.git("commit", "--quiet", "--allow-empty", "-m", message, env=env)

    def scan(self):
        return subprocess.run([str(SCAN), "--repo", str(self.repo), "--base", "HEAD~1"],
                              env=self.env, text=True, capture_output=True)

    def test_ai_co_author_trailer_is_a_hit(self):
        # catches: a model or lab co-author trailer reaching a public push
        self.commit("Fix\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>")
        result = self.scan()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("attribution: Co-Authored-By: Claude Opus 5.5", result.stdout)

    def test_generated_with_line_is_a_hit(self):
        self.commit("Fix\n\n\U0001f916 Generated with [Claude Code](https://claude.com/claude-code)")
        result = self.scan()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("attribution:", result.stdout)

    def test_human_co_author_is_clean(self):
        # catches: banning every Co-Authored-By trailer, including people
        self.commit("Fix\n\nCo-Authored-By: Jane Doe <jane@example.org>")
        self.assertEqual(self.scan().returncode, 0)

    def test_other_identity_is_a_hit(self):
        # catches: a per-repo or per-command identity drifting from the owner's one identity
        self.commit("Fix", name="Someone Else")
        result = self.scan()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("identity: Someone Else <other@example.org>", result.stdout)

    def test_the_one_identity_is_clean(self):
        self.commit("Fix")
        result = self.scan()
        self.assertEqual((result.returncode, result.stdout), (0, ""))
