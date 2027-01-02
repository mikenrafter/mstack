"""Reviewer replies as they arrive, and concern bars given at init.

fixtures/review-replies holds the six layer-10 replies whose findings were recorded as "0 new". Headings,
finding lines, locations and scores are as written; prose is cut and home paths are replaced.
"""
import json
import unittest
from pathlib import Path

from test_review_ledger import BUG, UM, RepoCase, rl
from test_review_ledger_v2 import V2, ledger

REPLIES = Path(__file__).resolve().parent / "fixtures" / "review-replies"
# The bars the layer-8 to layer-10 reviewers were briefed with, and Sol's layer-8b round-4 scores.
BRIEFED = {"legibility": 7, "error-paths": 8, "concurrency": 8, "durability": 8, "architecture": 9,
           "security": 9, "testability": 8, "structure": 7}
ROUND_4 = {"legibility": 8, "error-paths": 8, "concurrency": 9, "durability": 9, "architecture": 9,
           "security": 9, "testability": 8, "structure": 8}


def score_lines(scores):
    return "\n".join(f"SCORE[{concern}]: {n}/10" for concern, n in scores.items())


def parse(name):
    return rl.parse_reply((REPLIES / f"{name}.md").read_text())


class RealReplies(unittest.TestCase):
    def test_each_reply_parses_to_the_findings_a_person_counts(self):
        # why: layer 10 round 1 recorded "0 new" for a reply with six findings.
        # catches: a parser that knows only the one-line form, or that counts "- S20: ..." closures as findings
        expected = {  # counted by hand: (id, severity, needed for bar)
            "sol-r10-1": [("S1", "should", "yes"), ("S2", "should", "yes"), ("S3", "should", "yes"),
                          ("S4", "should", "yes"), ("S5", "should", "yes"), ("S6", "should", "yes")],
            "sol-r10-2": [(f"T{i}", "should", "yes") for i in range(1, 7)],
            "sol-r10-3": [(f"S{i}", "should", "yes") for i in (20, 21, 22)],
            "sol-r10-4": [],
            "fable-r10-1": [("F1", "should", "yes"), ("F2", "should", "yes")]
                           + [(f"F{i}", "nit", "no") for i in range(3, 11)],
            "fable-r10-2": [("S40", "should", "yes"), ("S41", "nit", "no"), ("S42", "nit", "no")],
        }
        for name, findings in expected.items():
            with self.subTest(name):
                text = (REPLIES / f"{name}.md").read_text()
                self.assertEqual([(f["id"], f["severity"], f["needed"]) for f in rl.parse_reply(text)[2]], findings)
                self.assertEqual(len(rl.parse_scores(text)[0]), 8)
                self.assertEqual(rl.unread_findings(text), [])

    def test_heading_findings_keep_location_claim_and_fix(self):
        # why: repeats and hot classes compare repo-relative locations; a worktree path never matches one.
        # catches: a finding read from its heading alone, or a location kept as /home/.../worktrees/...
        sol = parse("sol-r10-1")[2]
        source = "track-mic/src/main/kotlin/app/reverb/sources/"
        self.assertEqual(sol[0]["where"], [source + "FrameTimes.kt:29"])
        self.assertEqual(sol[2]["where"], [source + f"AndroidMicrophone.kt:{n}" for n in (23, 35, 65)])
        self.assertEqual(sol[0]["claim"], "initial timestamp fallback can put already-read sound in the future")
        self.assertTrue(sol[0]["fix"].startswith("when establishing the fallback"))
        fable = parse("fable-r10-1")[2]
        self.assertEqual(fable[0]["where"], [source + "MicSource.kt:55"])
        self.assertEqual(fable[5]["where"], [])  # F6 lists six places in its items and has no location line


class ReplyShapes(unittest.TestCase):
    def test_other_written_forms_of_one_finding(self):
        # why: each form is used in the same review folder, apart from Rn-k, which reviewers were briefed with.
        # catches: bold or a list dash hiding a finding; ":88" or "40-44" losing its file; a link kept as prose
        cases = {
            "**F1 [should] [needed for bar: yes] a/b.kt:17 It fails.**": ("F1", ["a/b.kt:17"], "It fails."),
            "**F2** [minor] [needed for bar: yes, see F1] a/b.kt:5-9, :88 It fails.": ("F2", ["a/b.kt:5", "a/b.kt:88"], "It fails."),
            "- S3 [should] [needed for bar: yes] [b.kt:4](/w/x.worktrees/y/a/b.kt:4) It fails.": ("S3", ["a/b.kt:4"], "It fails."),
            "R7-2: a/b.kt:12: It fails; needed for bar: yes": ("R7-2", ["a/b.kt:12"], "It fails"),
        }
        for line, want in cases.items():
            with self.subTest(line):
                f, = rl.parse_reply(line)[2]
                self.assertEqual((f["id"], f["where"], f["claim"]), want)
                self.assertEqual((f["severity"], f["needed"]), ("should", "yes"))

    def test_an_unreadable_finding_refuses_the_round_and_quotes_it(self):
        # why: a finding the parser cannot read must never become "0 new".
        # catches: a check that runs only when nothing parsed, or that saves the round before refusing
        unreadable = ("S1 [P2 / should]: a throwing write replays samples",
                      "**Q3** - low, needed for bar: no",
                      "[should] a.py:4 no id on this one",
                      "1. The write at a.py:4 replays samples",
                      "### Blocker: the write replays samples")
        for line in unreadable:
            with self.subTest(line):
                L = ledger(self)
                code, _, err = L.rnd("s1", f"SCORE: 6/10\nVERDICT: CHANGES\n{line}\n")
                self.assertEqual(code, 2)
                self.assertIn(line, err)
                self.assertEqual(L.data()["rounds"], [])
        L = ledger(self)
        code, _, err = L.rnd("s1", f"SCORE: 6/10\nVERDICT: CHANGES\n{BUG}\nS2 [P2 / should]: second one\n")
        self.assertEqual(code, 2)
        self.assertIn("S2 [P2 / should]", err)
        self.assertNotIn(BUG, err)

    def test_an_approval_that_only_discusses_old_ids_is_recorded_with_a_note(self):
        # why: layer 10 round 4 approves and describes S20-S42 without the word "resolved".
        # catches: the loud failure firing on a clean approval, or the unread answers passing without a word
        L = ledger(self)
        scores = {"testability": 8}
        L.rnd_ok("s1", "SCORE: 6/10\nVERDICT: CHANGES\nS20 [should] [needed for bar: yes] a.py:1 bad")
        code, out, err = L.rnd("s2", score_lines(scores) + "\n" + (REPLIES / "sol-r10-4.md").read_text())
        self.assertEqual(code, 0, err)
        self.assertIn("0 new", out)
        self.assertRegex(out, r"note: .*S20")
        self.assertEqual(L.data()["findings"]["S20"]["status"], "open")

    def test_ids_outside_the_s_series_do_not_break_numbering(self):
        # why: the next brief numbers from the highest S id; N ids belong to the nit stash.
        # catches: int("10-1") crashing the next brief, or a finding N1 hidden behind stash item N1
        L = ledger(self)
        L.rnd_ok("s1", "SCORE: 6/10\nR10-1: a.py:1: bad; needed for bar: yes\n"
                 "N1 [should] [needed for bar: yes] b.py:2 worse")
        self.assertEqual(list(L.data()["findings"]), ["R10-1", "S1"])
        self.assertIn("Number new findings from S2 up", L.run("brief"))


MIXED_REPLY = """# Layer 3, round 2

Reviewed `abc..def`. For the findings below, "needed for bar: yes" means it must be fixed before approval.
The retry at a.py:12 is the part I read twice.

## Findings

### S4 [minor] needed for bar: no - the helper name is vague

`lib/a.py:40`

`lib/a.py:41` repeats the name.

Smallest fix: rename it.

S5 [should] [needed for bar: yes] lib/c.py:7 the cache outlives its owner. Fix: scope it
%s
## Earlier findings

- **S1:** `lib/b.py:9` now guards both callers.
- S2 closed (pending device validation).

## Validation

- `python3 -m unittest`: 12 passed.

VERDICT: CHANGES
SCORE[testability]: 7/10 (S5)
"""
HEADING_BLOCKER = """
### Blocker: lib/b.py:4 still loses data

The second writer wins after a reset.
"""


class ReviewRoundOne(unittest.TestCase):
    """Sol's findings R1-1 to R1-4 on the first version of this parser."""

    def test_closed_and_resolved_settle_a_finding_only_as_a_whole_sentence(self):
        # why: exceeds budget for false closure (R1-1): "closed (pending device validation)" closed a blocking
        #      finding without a note. Later sentences are evidence; the same sentence may take the answer back.
        # catches: one rule for "closed" and another for "resolved", a file name's dot read as the sentence end,
        #      or a qualification missed because it is not on a list of words
        for word in ("closed", "resolved", "Closed"):
            for answer, status in ((f"S1 {word}", "resolved"), (f"S1 {word}.", "resolved"),
                                   (f"- **S1:** {word}.", "resolved"), (f"**S1 {word}.**", "resolved"),
                                   (f"- **S1** {word}. `MicSource.kt:60` reads again (pending a device run).", "resolved"),
                                   (f"S1 {word} (pending device validation)", "open"),
                                   (f"S1 {word} (pending device validation).", "open"),
                                   (f"S1 {word} once the test runs.", "open"),
                                   (f"S1 {word}, except for b.dart.", "open"),
                                   (f"S1 {word}: in the code, unproved.", "open"),
                                   (f"S1 partly {word}.", "open")):
                with self.subTest(answer):
                    L = ledger(self)
                    L.rnd_ok("s1", f"SCORE: 6/10\nVERDICT: CHANGES\n{BUG}")
                    code, out, err = L.rnd("s2", f"SCORE: 9/10\nVERDICT: APPROVE\n{answer}")
                    self.assertEqual(code, 0, err)
                    self.assertEqual(L.data()["findings"]["S1"]["status"], status)
                    self.assertEqual("note: S1 (stays open)" in out, status == "open")

    def test_a_wrapped_sentence_is_judged_whole(self):
        # why: exceeds budget for line wrapping (R2-1): "S1 closed" with "(pending ...)" on the next line resolved.
        # catches: joining only indented lines, only one line, or a line that starts something else
        for word in ("closed", "resolved"):
            for answer, status in ((f"S1 {word}\n  (pending device validation)", "open"),
                                   (f"S1 {word}\n(pending device validation)", "open"),
                                   (f"- **S1** {word}\n  once the\n  test runs.", "open"),
                                   (f"S1 {word}.\n  The test passes (pending a device run).", "resolved"),
                                   (f"S1 {word}\n\nThe rest reads well.", "resolved"),
                                   (f"S1 {word}\nS9 still open: other", "resolved"),
                                   (f"S1 {word}\n- The rest reads well.", "resolved"),
                                   (f"S1 {word}\n## Validation", "resolved"),
                                   (f"S1 {word}\nSCORE[testability]: 9/10", "resolved")):
                with self.subTest(answer):
                    L = ledger(self)
                    L.rnd_ok("s1", f"SCORE: 6/10\nVERDICT: CHANGES\n{BUG}")
                    code, out, err = L.rnd("s2", f"SCORE: 9/10\nVERDICT: APPROVE\n{answer}")
                    self.assertEqual(code, 0, err)
                    self.assertEqual(L.data()["findings"]["S1"]["status"], status)
                    self.assertEqual("note: S1 (stays open)" in out, status == "open")
        # A finding wrapped under a closure is still a finding.
        self.assertEqual(rl.unread_findings("S1 closed.\n  b.py:4 still loses data"), ["b.py:4 still loses data"])

    def test_a_finding_id_is_checked_under_any_heading(self):
        # why: exceeds budget for evidence scoping (R2-2): "- S2 b.py:4 still loses data" vanished under Evidence.
        # catches: an exemption that looks at the heading or the finding above before the id
        for line in ("- S2 b.py:4 still loses data", "- S2: still loses data"):
            for above in ("## Evidence", "## Other", "## Validation"):
                with self.subTest(line, above=above):
                    L = ledger(self)
                    code, _, err = L.rnd("s1", f"SCORE: 6/10\nVERDICT: CHANGES\n{above}\n{line}\n")
                    self.assertEqual(code, 2)
                    self.assertIn(f"> {line}", err)
                    self.assertEqual(L.data()["rounds"], [])
        for finding in ("S1 [should] Dead leftovers.", "### S1 [major] needed for bar: yes - dead leftovers"):
            self.assertEqual(rl.unread_findings(f"{finding}\n- S2 b.py:4 still loses data"), ["- S2 b.py:4 still loses data"])

    def test_files_listed_as_evidence_are_not_findings(self):
        # why: exceeds budget for false refusals: layer 8d lists the files it read under "VALIDATION".
        # catches: an evidence section that also hides a blocker, or that never ends at the next heading
        listed = "- `b.py:4-90` and `c.py:7`;\n"
        for heading in ("## VALIDATION", "### Files read", "## Validation and evidence"):
            self.assertEqual(rl.unread_findings(f"VERDICT: CHANGES\n{heading}\n\n{listed}"), [])
        self.assertEqual(rl.unread_findings(f"## Evidence\n{listed}- Blocker: b.py:4 loses data\n## Other\n{listed}"),
                         ["- Blocker: b.py:4 loses data", listed.strip()])

    def test_unread_findings_are_told_from_prose_line_by_line(self):
        # why: exceeds budget for telling findings from prose: R1-2 lost a blocker beside a readable nit; R1-3 refused a sentence that quotes the marker.
        # catches: a check that stops once something parsed, or one that matches the marker anywhere
        nit = "S1 [nit] [needed for bar: no] a.py:1 rename"
        cases = {  # line: refused
            "### Blocker: b.py:4 still loses data": True,
            "**Major** - the write is lost": True,
            "b.py:4 still loses data": True,
            "- `lib/b.py:4`: still loses data": True,
            "S2: b.py:4 still loses data": True,
            "S2 - low, needed for bar: yes": True,
            'For the findings below, "needed for bar: yes" means it must be fixed before approval.': False,
            "Nothing else is needed for bar: yes items are all listed.": False,
            "The write at b.py:4 is fine.": False,
            "Should the cache move, needed for bar: no longer applies.": False,
            "At 12:30 the run ended.": False,
        }
        for first in (nit, BUG):
            for line, refused in cases.items():
                with self.subTest(line, first=first[:9]):
                    L = ledger(self)
                    code, _, err = L.rnd("s1", f"SCORE: 6/10\nVERDICT: CHANGES\n{first}\n{line}\n")
                    self.assertEqual(code, 2 if refused else 0, err)
                    self.assertEqual(f"> {line}" in err, refused)
                    self.assertEqual(len(L.data()["rounds"]), 0 if refused else 1)

    def test_places_listed_under_a_finding_are_its_detail(self):
        # why: exceeds budget for false refusals: layer 11's F10 reads "Dead or misleading leftovers." with a list of places; it was refused.
        # catches: every location bullet taken for a new finding, or none of them
        places = "\n- `b.py:4` `judge()` has no caller.\n"
        self.assertEqual(rl.unread_findings("F10 [should] [needed for bar: yes] Dead leftovers." + places), [])
        self.assertEqual(rl.unread_findings("F10 [should] [needed for bar: yes] a.py:1 Dead leftovers." + places),
                         ["- `b.py:4` `judge()` has no caller."])

    def test_a_full_mixed_reply(self):
        # why: exceeds budget for the whole reply, where the rules interact: real replies mix prose, two finding forms, old ids and evidence; only the blocker is unreadable.
        # catches: refusing or quoting any other line, or recording the reply without the blocker
        L = ledger(self)
        L.rnd_ok("s1", f"SCORE: 6/10\n{BUG}\nS2 [should] [needed for bar: yes] b.py:2 second")
        code, _, err = L.rnd("s2", MIXED_REPLY % HEADING_BLOCKER)
        self.assertEqual(code, 2)
        self.assertEqual([line for line in err.splitlines() if line.startswith("  > ")],
                         ["  > ### Blocker: lib/b.py:4 still loses data"])
        code, out, err = L.rnd("s2", MIXED_REPLY % "")
        self.assertEqual(code, 0, err)
        self.assertIn("1 new", out)
        self.assertIn("note: S1 (stays open), S2 (stays open)", out)
        self.assertEqual(L.data()["findings"]["S5"]["where"], ["lib/c.py:7"])

    def test_an_unknown_id_that_is_only_discussed_is_named(self):
        # why: exceeds budget for ids the ledger lacks: "F3: ..." may be another reviewer's stashed finding or a new one without a severity.
        # catches: dropping it in silence because no ledger finding has that id
        L = ledger(self)
        code, out, err = L.rnd("s1", f"SCORE: 6/10\nVERDICT: CHANGES\n{BUG}\n- **F3:** the notice is redrawn too late")
        self.assertEqual(code, 0, err)
        self.assertIn("F3 (not in the ledger)", out)

    def test_tier_two_stuck_names_the_concern(self):
        # why: exceeds budget for the separate tier-two stop (R1-4): the tier-two stop gave only the generic message.
        # catches: the list added to the tier-one cap alone
        L = V2(self, schema=None)
        L.rnd_ok("s1", "SCORE: 8/10", author=None)
        L.checkpoint()
        for sha in ("s2", "s3"):
            L.rnd_ok(sha, "SCORE[testability]: 7/10", "opus", author=None, tier=2)
        self.assertEqual(L.head(), "STOP-STUCK")
        self.assertIn("testability 7 < 8", L.nxt())


class ConcernBars(RepoCase):
    def setUp(self):
        super().setUp()
        self.touch("a.txt")
        self.bars = self.root / "bars.json"
        self.bars.write_text(json.dumps(BRIEFED))

    def briefed(self, *flags):
        L = V2(self)
        L.path = str(self.root / "l.json")
        _, data = self.init("--shape", "rewrite", *flags, ledger=L.path)
        L.focus()
        return L, data

    def refused(self, *flags):
        L = V2(self)
        path = self.root / "refused.json"
        L.path = str(path)
        code, _, err = L.call("init", "--repo", str(self.repo), "--base", self.base, "--intent", "x",
                              "--usage-model", UM, "--shape", "rewrite", *flags)
        self.assertEqual(code, 2, err)
        self.assertFalse(path.exists())
        return err

    def test_the_layer_8b_scores_pass_their_own_bars(self):
        # why: layer 8b was STOP-STUCK although every score met the bar its reviewer was given.
        # catches: bars flattened to their maximum, in the verdict or on the page
        named = [x for c, n in BRIEFED.items() for x in ("--bar", f"{c}={n}")]
        for flags in (("--bars", str(self.bars)), ("--bars", json.dumps(BRIEFED)), named):
            L, data = self.briefed(*flags)
            self.assertEqual(data["concerns"], BRIEFED)
            L.rnd_ok(self.base, score_lines(ROUND_4) + "\nVERDICT: APPROVE")
            self.assertEqual(L.head(), "CHECKPOINT")
        page = self.root / "page.html"
        L.run("html", str(page))
        self.assertIn("8 · bar 7", page.read_text())
        self.assertIn("9 · bar 9", page.read_text())

    def test_one_concern_below_its_own_bar_ends_stuck_and_is_named(self):
        # why: 8 passes legibility (7) and fails architecture (9); only the second may hold the review.
        # catches: judging by the lowest bar or the average, or a stop that names neither the concern nor the open finding
        L, _ = self.briefed("--bars", str(self.bars))
        for reviewer in ("sol", "opus", "fable", "sol", "opus"):
            L.rnd_ok(self.base, score_lines({**ROUND_4, "architecture": 8}) + f"\nVERDICT: CHANGES\n{BUG}", reviewer)
            if L.head() == "STEP-BACK":
                L.run("new-approach", "--mechanism", "one owner")
        self.assertEqual(L.head(), "STOP-STUCK")
        self.assertIn("architecture 8 < 9, S1, S2, S3, S4, S5 open)", L.nxt())
        self.assertNotIn("legibility", L.nxt())

    def test_bars_below_the_suggestion_need_a_reason_per_concern(self):
        # why: naming bars must not become a way round the written reason a low --bar needs.
        # catches: comparing only the maximum, so architecture=6 hides behind security=9
        err = self.refused("--bars", json.dumps({**BRIEFED, "architecture": 6}))
        self.assertIn("architecture 6 < 9", err)
        self.assertIn("--bar-reason", err)
        self.assertNotIn("legibility", err)
        _, data = self.briefed("--bars", json.dumps({**BRIEFED, "architecture": 6}), "--bar-reason", "owner")
        self.assertEqual(data["concerns"]["architecture"], 6)

    def test_bad_bars_are_refused(self):
        # why: a mistyped bars file must not quietly leave a concern at another bar.
        # catches: ignored unknown keys (the region history in review/bars.json), or a silent winner on conflict
        self.assertIn("history", self.refused("--bars", '{"history": []}'))
        self.assertIn("6..10", self.refused("--bars", '{"docs": 11}'))
        self.assertIn("JSON", self.refused("--bars", str(self.root / "missing.json")))
        self.assertIn("once", self.refused("--bars", '{"docs": 8}', "--bar", "docs=9"))
        self.assertIn("mix", self.refused("--bars", '{"docs": 8}', "--bar", "9"))

    def test_named_bars_survive_hardening(self):
        # why: hardening raises bars; it must not drop one that was set above the table.
        # catches: hardening rebuilding every bar from the table alone
        L, _ = self.briefed("--bars", '{"docs": 9}')
        L.run("hardening")
        self.assertEqual(L.data()["concerns"]["docs"], 9)

    def test_a_ledger_without_concern_bars_still_uses_its_one_bar(self):
        # why: old ledgers hold only "bar". Over the launch budget because this file covers two separate
        #      defects, reply parsing and concern bars.
        # catches: a per-concern rule that passes when there are no concerns to check
        L = V2(self, schema=None)
        old = {k: v for k, v in L.data().items() if k not in ("concerns", "bar_table", "schema")}
        for score, step in ((7, "ROUND"), (8, "CHECKPOINT")):
            Path(L.path).write_text(json.dumps({**old, "bar": 8}))
            L.rnd_ok("s1", f"SCORE: {score}/10")
            self.assertEqual(L.head(), step)


if __name__ == "__main__":
    unittest.main()
