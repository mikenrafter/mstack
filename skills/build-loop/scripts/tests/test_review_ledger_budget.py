"""Fix-round line budget and the one-round-earlier schedule (owner, 2026-12-17: SB 2, SB 3, SB 3a, SB 7).

A fix round (a round after another in the same phase and approach) may add 200 credited core lines per
critical finding it answers. Over that it is accepted with a warning and recorded as large; after a
large fix round the review ends one round early (Fable at round 2, step-back after 2 rounds on an
approach, STOP-STUCK after 4). A round after a step-back (new approach) is exempt from both.
Run: python3 -I -m unittest discover -s scripts/tests
"""
import json
import os
import shutil
import tempfile
import subprocess
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tests"))
from checkset_fixture import ChecksetFixture
from test_review_ledger import rl
from unittest import mock

from test_review_ledger_v2 import BELOW, CHANGES, OTHER_SHOULD, V2


class NoPanel(unittest.TestCase):
    """`round` starts a background panel writer when T3's panel variables are set; keep tests off it."""

    def setUp(self):
        self.enterContext(mock.patch.dict(os.environ, {k: "" for k in ("T3_PANEL_URL", "T3_THREAD_ID",
                                                                       "T3_PANEL_TOKEN")}))


class Budget(NoPanel):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.seed = Path(temporary.name) / "repo"
        cls.seed.mkdir()
        def git_seed(*args):
            return subprocess.run(["git", "-C", str(cls.seed), *args], check=True,
                                  capture_output=True, text=True).stdout.strip()
        git_seed("init", "-q")
        git_seed("config", "user.email", "t@example.invalid")
        git_seed("config", "user.name", "t")
        git_seed("config", "gc.auto", "0")
        git_seed("config", "maintenance.auto", "false")
        (cls.seed / "lib").mkdir()
        (cls.seed / "lib/a.dart").write_text("final x = 1;\n" * 10)
        git_seed("add", "-A")
        git_seed("commit", "-qm", "grow 10")
        cls.seed_sha = git_seed("rev-parse", "HEAD")
        cls.checkset = ChecksetFixture()

    def setUp(self):
        super().setUp()
        if self._testMethodName != "test_fix_budget_compares_exact_shas_with_head_elsewhere":
            self.enterContext(mock.patch.object(rl, "subprocess", self.checkset))
        self.make()

    def make(self, pilot=False):
        self.ledger = V2(self, bar=None, extra=("--pilot",)) if pilot else V2(self)
        self.ledger.focus()
        self.repo = Path(self.ledger.dir.name) / "repo"
        shutil.copytree(self.seed, self.repo)
        self.lines = 10
        self.sha1 = self.seed_sha
        data = self.ledger.data()
        data["repo"] = str(self.repo)
        Path(self.ledger.path).write_text(json.dumps(data, indent=1) + "\n")

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.repo), *args], check=True, capture_output=True,
                              text=True).stdout.strip()

    def grow(self, code, comments=0):
        """Commit `code` more top-level code lines (and comment lines) in lib/a.dart; return the sha."""
        self.lines += code
        path = self.repo / "lib" / "a.dart"
        path.parent.mkdir(exist_ok=True)
        old = path.read_text() if path.exists() else ""
        path.write_text(old + "final x = 1;\n" * code + "// why\n" * comments)
        self.git("add", "-A")
        self.git("commit", "-qm", f"grow {code}")
        return self.git("rev-parse", "HEAD")

    def fix(self):
        return self.ledger.data()["rounds"][-1].get("fix")

    def test_fix_budget_compares_exact_shas_with_head_elsewhere(self):
        # why: the reviewed SHA may be on another branch; merge-base or HEAD changes its fix budget.
        # catches: passing only --base to checkset, or resolving a merge-base for the fix interval.
        self.git("checkout", "-qb", "side")
        previous = self.grow(5)
        self.ledger.rnd_ok(previous, CHANGES, "sol", "sonnet")
        self.git("checkout", "-q", self.sha1)
        target = self.grow(9, comments=4)
        (self.repo / "README.md").write_text("doc\n" * 2)
        (self.repo / "config.json").write_text("row\n" * 3)
        self.git("add", "-A")
        self.git("commit", "-qm", "docs and config")
        target = self.git("rev-parse", "HEAD")
        self.git("checkout", "-q", self.sha1)
        self.ledger.rnd_ok(target, BELOW, "opus", "sonnet")
        # Previous has 15 code, target 19: four added code - two comment - two doc + three config = 3.
        self.assertEqual(self.fix(), {"since": previous, "code": 4, "comments": 4,
                                    "body_blanks": 0, "docs": 2, "other": 3, "credited": 3,
                                    "critical": 1, "allowance": 200, "large": False})

    def test_over_budget_fix_round_is_accepted_and_marked_large(self):
        # why: SB 7 soft cap: an over-budget fix round is recorded with a warning, never refused.
        # catches: a refusal, or a budget that ignores the critical-finding count.
        self.ledger.rnd_ok(self.sha1, CHANGES, "sol", "sonnet")
        sha2 = self.grow(250)
        code, out, err = self.ledger.rnd(sha2, BELOW, "fable", "sonnet")
        self.assertEqual(code, 0, err)
        self.assertIn("warning", out)
        self.assertIn("large", out)
        fix = self.fix()
        self.assertEqual((fix["credited"], fix["allowance"], fix["large"]), (250, 200, True))

    def test_large_fix_moves_fable_to_round_2(self):
        # why: C: after a large fix round Fable moves from round 3 to round 2.
        self.ledger.rnd_ok(self.sha1, CHANGES, "sol", "sonnet")
        self.grow(250)
        self.assertIn("fable", self.ledger.nxt())
        self.assertIn("large", self.ledger.nxt())
        code, _, err = self.ledger.rnd(self.git("rev-parse", "HEAD"), BELOW, "opus", "sonnet")
        self.assertNotEqual(code, 0)
        self.assertIn("fable", err)

    def test_within_budget_keeps_the_usual_schedule(self):
        # catches: shortening every review instead of only large ones (SB 3).
        self.ledger.rnd_ok(self.sha1, CHANGES, "sol", "sonnet")
        self.ledger.rnd_ok(self.grow(150), BELOW, "opus", "sonnet")
        self.assertFalse(self.fix()["large"])
        self.assertIn("round 3", self.ledger.nxt())
        self.assertIn("fable", self.ledger.nxt())

    def test_allowance_counts_only_findings_this_fix_answers(self):
        # why: SB 2: the allowance is per critical finding the fix answers.
        # catches: findings fixed in an earlier interval inflating a later allowance.
        self.ledger.rnd_ok(self.sha1, CHANGES, "sol", "sonnet")
        self.ledger.run("outcome", "S1", "fixed")
        self.ledger.rnd_ok(self.grow(10), OTHER_SHOULD, "opus", "sonnet")
        self.ledger.rnd_ok(self.grow(250), BELOW, "fable", "sonnet")
        self.assertEqual((self.fix()["critical"], self.fix()["allowance"], self.fix()["large"]),
                         (1, 200, True))

    def test_credits_count_toward_the_budget(self):
        # why: 2 comment lines take 1 off (SB 2): 240 code + 100 comments = 190 credited.
        self.ledger.rnd_ok(self.sha1, CHANGES, "sol", "sonnet")
        self.ledger.rnd_ok(self.grow(240, comments=100), BELOW, "opus", "sonnet")
        self.assertEqual((self.fix()["credited"], self.fix()["large"]), (190, False))

    def test_docs_and_config_use_the_shared_fix_budget(self):
        # why: the fix budget formerly ignored both doc credit and config additions.
        # catches: review-ledger uses source-only credited or omits raw docs and other.
        self.ledger.rnd_ok(self.sha1, CHANGES, "sol", "sonnet")
        self.grow(240, comments=100)
        (self.repo / "README.md").write_text("doc\n" * 50)
        (self.repo / "settings.json").write_text("entry\n" * 20)
        self.git("add", "-A")
        self.git("commit", "-qm", "docs and config")
        self.ledger.rnd_ok(self.git("rev-parse", "HEAD"), BELOW, "opus", "sonnet")
        fix = self.fix()
        # 240 - 100/2 - 50 + 20 = 160, within the one-finding allowance.
        self.assertEqual((fix["credited"], fix["large"]), (160, False))
        self.assertEqual((fix["docs"], fix["other"]), (50, 20))

    def test_config_additions_can_make_a_fix_large(self):
        # why: counting config must also affect the warning and shortened review schedule.
        # catches: credited includes config but large still compares the source-only total.
        self.ledger.rnd_ok(self.sha1, CHANGES, "sol", "sonnet")
        self.grow(190)
        (self.repo / "settings.json").write_text("entry\n" * 20)
        self.git("add", "-A")
        self.git("commit", "-qm", "config")
        self.assertIn("fable", self.ledger.nxt())
        self.ledger.rnd_ok(self.git("rev-parse", "HEAD"), BELOW, "fable", "sonnet")
        self.assertEqual((self.fix()["credited"], self.fix()["large"]), (210, True))

    def test_large_review_ends_one_round_early(self):
        # why: C: step-back after 2 rounds on an approach, post-pivot rounds 3-4, STOP-STUCK after 4.
        self.ledger.rnd_ok(self.sha1, CHANGES, "sol", "sonnet")
        self.ledger.rnd_ok(self.grow(250), BELOW, "fable", "sonnet")
        self.assertEqual(self.ledger.head(), "STEP-BACK")
        self.ledger.run("new-approach", "--mechanism", "shared handlers re-implemented per screen")
        self.ledger.rnd_ok(self.grow(900), BELOW, "sol", "sonnet")
        self.ledger.rnd_ok(self.grow(5), BELOW, "opus", "sonnet")
        self.assertEqual(self.ledger.head(), "STOP-STUCK")

    def test_step_back_round_is_exempt(self):
        # why: SB 3: a step-back reshapes the PR, so its round has no budget and is never large.
        # catches: a large post-pivot round shortening the review a second time, or a warning on it.
        self.ledger.rnd_ok(self.sha1, CHANGES, "sol", "sonnet")
        self.ledger.rnd_ok(self.grow(10), BELOW, "opus", "sonnet")
        self.ledger.rnd_ok(self.grow(10), BELOW, "fable", "sonnet")
        self.assertEqual(self.ledger.head(), "STEP-BACK")
        self.ledger.run("new-approach", "--mechanism", "wrong seam")
        code, out, err = self.ledger.rnd(self.grow(900), BELOW, "sol", "sonnet")
        self.assertEqual(code, 0, err)
        self.assertNotIn("warning", out)
        self.assertIsNone(self.fix())
        self.ledger.argue(self.ledger.data()["rounds"][-1]["exchange_minimum"])
        self.assertIn("round 2", self.ledger.nxt())

    def test_pilot_schedule_is_unchanged(self):
        # why: C: "pilot unchanged": a large fix in a pilot still warns but does not cut the total cap.
        # catches: shortening the pilot, whose Fable round is already round 2.
        self.make(pilot=True)
        self.ledger.rnd_ok(self.sha1, CHANGES, "sol", "sonnet")
        self.ledger.rnd_ok(self.grow(250), BELOW, "fable", "sonnet")
        self.assertTrue(self.fix()["large"])
        self.ledger.run("new-approach", "--mechanism", "regex parsing")
        self.ledger.rnd_ok(self.grow(5), BELOW, "sol", "sonnet")
        self.ledger.rnd_ok(self.grow(5), BELOW, "opus", "sonnet")
        self.assertEqual(self.ledger.head(), "ROUND")


class StructureScore(NoPanel):
    def test_structural_rounds_and_step_back_ask_for_the_structure_score(self):
        # why: SB 5: structure is scored at every STEP-BACK and in the structural stage, not in pilots.
        # catches: a brief that never asks, so the concern is never scored.
        ledger = V2(self)
        ledger.focus()
        self.assertIn("SCORE[structure]", ledger.run("brief"))
        ledger.rnd_ok("sha1", BELOW, "sol", "sonnet")
        ledger.rnd_ok("sha2", BELOW, "opus", "sonnet")
        ledger.rnd_ok("sha3", BELOW, "fable", "sonnet")
        self.assertEqual(ledger.head(), "STEP-BACK")
        brief = ledger.run("brief")
        self.assertIn("SCORE[structure]", brief)
        self.assertIn("structure.md", brief)
        pilot = V2(self, bar=None, extra=("--pilot",))
        pilot.focus()
        self.assertNotIn("SCORE[structure]", pilot.run("brief"))


if __name__ == "__main__":
    unittest.main()
