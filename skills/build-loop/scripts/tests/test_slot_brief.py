import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tests"))
from cli_support import run_cli

SCRIPT = Path(__file__).resolve().parents[1] / "slot-brief"


def run(slot, model, *args):
    runner = subprocess.run if slot == "red" else run_cli
    return runner(
        [sys.executable, "-I", str(SCRIPT), "--slot", slot, "--model", model, *args],
        capture_output=True, text=True,
    )


class SlotBriefTests(unittest.TestCase):
    # why: Wraps the role lookup, intervention join and text renderer in one golden.
    # catches: omitting checks or modifying the exact lines to paste.
    def test_sol_red_text(self):
        result = run("red", "Sol")
        self.assertEqual((result.returncode, result.stdout), (0, """\
red / Sol: ok-with-interventions

Brief lines
Heavy builds run on Boat (or qex); keep ≥1 GB free on /.
Name the existing code that already does this, or say in one line why it cannot be reused.

Orchestrator checks
- Name the build host before dispatch. On a disk-full report, run nix-store --gc as specified by the host recovery procedure, then resume the run.
- Count reimplementations sent back in review. Verify against the agreed baseline in the five-minute check-in.
- If .git is read-only in the child, verify and apply the bundle using the orchestrator procedure in sol.md.

Pairing constraints
- Choose different bundles for red and green. B1 leans Sol red, then Sonnet green, and alternates fixes, starting with the model that did not write the first build. A recorded owner-approved structural exception does not create a budget waiver. Bundles (owner 2026-12-03): a different bundle (model + intervention set) satisfies every separation here; the model may differ, or repeat when that saves cost (slots.md).
  To give Sol green, allocate Sonnet red or the documented Opus red exception. If Sol already wrote red and Claude is out, queue green or use an eligible fallback within its documented scope.
- Holdout writer is red and must differ from green. Have red or the orchestrator run against the pinned green revision in scratch, without green authorship. At bar 9+ the cases and revealing output remain hidden throughout implementation. Bundles (owner 2026-12-03): a different bundle (model + intervention set) satisfies every separation here; the model may differ, or repeat when that saves cost (slots.md).
  Giving Sol green makes the sealed role unavailable to that Sol bundle for that slice; another Sol bundle may hold it when that saves cost. Keep the read, execution and disclosure responsibilities with the independent side.
- The spec gate did not write the spec, red tests or checklist. Prefer Sol after Sonnet red, otherwise Neon or Opus. In sliced work, reserve this model before green is ready. Bundles (owner 2026-12-03): a different bundle (model + intervention set) satisfies every separation here; the model may differ, or repeat when that saves cost (slots.md).
  Sol red normally consumes its independent spec-gate option. Sonnet red with Sol green can also use Sol to gate the red/spec if Sol had no authorship there and the slot can be scheduled. The gate never substitutes for final review.
- Reviewers must differ from every code author in the reviewed range. Round 1 and tier 2 look from base. Later rounds look since the prior reviewed SHA. Record every author and effort. Comment-only fixes are the documented exception. Bundles (owner 2026-12-03): a different bundle (model + intervention set) satisfies every separation here; the model may differ, or repeat when that saves cost (slots.md).
  Sol green removes its bundle from review of the full diff, and a Sol fix removes its bundle from the immediate diff-only review; a different Sol bundle may review when that saves cost. Budget savings can move the next review to Opus or Neon. Pin any required later independent reviewer before assigning authors.
- Fable 5.2+ at high effort owns structural round 3 and pilot round 2. If an early structural pass requires tier 2, use fresh Opus unless Opus authored the reviewed diff, then use Fable if independent. Passing after round 3 starts the checkpoint and optional Fable cull.
  An out-of-budget pinned model can delay the ship call. Giving Fable implementation work can eliminate the required independent reviewer. Giving Opus some code consumes the Opus tier-2 route for that diff.
- Owner pins, primary-provider availability, effort, Claude’s working and reviewer caps, and Gemini’s shared Pro window constrain the feasible schedule. Return to defaults at a phase boundary after budget recovers.
  Compare budget across complete eligible pairings. Budget for a later reviewer, including waiting for a named option, before exhausting the planned provider.
"""))

    # why: Conditional UI lines must be available to copy without becoming part of every brief.
    # catches: treating the UI intervention as universal or dropping it.
    def test_sol_green_labels_ui_scope(self):
        result = run("green", "Sol", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        brief = json.loads(result.stdout)
        self.assertEqual(brief["brief_lines"][0], "Heavy builds run on Boat (or qex); keep ≥1 GB free on /.")
        ui, = brief["conditional_interventions"]
        self.assertEqual(ui["when"], "UI work")
        line = "Restate the UI change: what moves, what changes, what stays. Confirm it before building, with a sketch when layout is involved."
        self.assertIn(line, ui["brief_lines"])
        self.assertNotIn(line, brief["brief_lines"])

    # why: A slot with no intervention still needs its own model's pairing conditions.
    # catches: borrowing the condition or intervention from a neighboring model in the matrix.
    def test_opus_green_includes_condition(self):
        result = run("green", "opus", "--json")
        brief = json.loads(result.stdout)
        self.assertEqual((result.returncode, brief["status"], brief["condition"], brief["brief_lines"]),
                         (0, "ok", "Document B2 rationale and preserve separation from red.", []))

    # why: --trial changes the status gate's exit code and retains the cell's standing.
    # catches: treating not-yet and never as eligible or rewriting their standing in trial mode.
    def test_trial_status_gate(self):
        for slot, model, status in (
            ("orchestrator", "Sol", "not-yet"),
            ("round3-reviewer", "Sol", "never"),
        ):
            for options, code in (((), 1), (("--trial",), 0)):
                with self.subTest(slot=slot, options=options):
                    result = run(slot, model, "--json", *options)
                    self.assertEqual((result.returncode, json.loads(result.stdout)["status"]), (code, status))

    # why: Several tentative cells share generic trials, while Sol orchestration has its own.
    # catches: ignoring the cell's trial ID and showing the generic orchestrator trial.
    def test_sol_orchestrator_trial_plan(self):
        result = run("orchestrator", "Sol", "--trial", "--json")
        plan = json.loads(result.stdout)["trial"]
        self.assertTrue(plan["smallest_trial"].startswith("Replay one prior phase handoff"))
        self.assertEqual(plan["unlocks"], "supervised pilot consideration only")
        self.assertIn("Reread the decisions list before you reply. Never reopen a settled decision without new evidence.",
                      json.loads(result.stdout)["brief_lines"])
        copy_trial = run("copy", "Sol", "--trial", "--json")
        self.assertEqual(json.loads(copy_trial.stdout)["brief_lines"], [
            "List every rule in <format sources> and every visible property of <reference>, then hand back a checklist mapping each one to where your output meets it.",
        ])

    # why: The candidate takes the selected seat, even when only the other author is supplied.
    # catches: checking only two supplied flags or comparing raw case-sensitive names.
    def test_red_green_conflict_uses_candidate(self):
        for slot, option in (("red", "--green-author"), ("green", "--red-author")):
            with self.subTest(slot=slot):
                conflict = run(slot, "Sol", option, "sol", "--trial", "--json")
                independent = run(slot, "Sol", option, "Sonnet", "--json")
                self.assertEqual((conflict.returncode, independent.returncode), (1, 0))
                self.assertEqual(json.loads(conflict.stdout)["pairing_conflicts"][0]["id"], "red-green")

    # why: Red and green may already be assigned while planning a reviewer or a gate.
    # catches: only applying the independence check while filling red or green.
    def test_existing_red_green_conflict_applies_to_review(self):
        result = run("tier1-reviewer", "Opus", "--red-author", "Sol", "--green-author", "Sol", "--json")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["pairing_conflicts"][0]["id"], "red-green")

    # why: Full-diff and incremental reviews can include authors other than red and green.
    # catches: checking only green or only the first repeated --author flag.
    def test_review_checks_every_supplied_author(self):
        for authors in (("--red-author", "Sol"), ("--green-author", "Sol"),
                        ("--author", "Neon", "--author", "Sol")):
            with self.subTest(authors=authors):
                conflict = run("tier1-reviewer", "Sol", *authors, "--json")
                self.assertEqual(conflict.returncode, 1)
                self.assertEqual(json.loads(conflict.stdout)["pairing_conflicts"][0]["id"], "r2")
        self.assertEqual(run("tier1-reviewer", "Sol", "--red-author", "Sonnet", "--author", "Opus").returncode, 0)

    # why: The spec gate must be independent of red even if it supplies green later.
    # catches: using reviewer and code authorship rules for the spec gate.
    def test_spec_gate_allows_future_green_author(self):
        good = run("spec-gate", "Sol", "--red-author", "Sonnet", "--green-author", "Sol", "--json")
        bad = run("spec-gate", "Sol", "--red-author", "Sonnet", "--author", "Sol", "--json")
        self.assertEqual((good.returncode, bad.returncode), (0, 1))
        self.assertEqual(json.loads(bad.stdout)["pairing_conflicts"][0]["id"], "spec")

    # why: Holdouts stay on the independent side. Only the runner can be the orchestrator.
    # catches: applying either role's authorship rule to both roles.
    def test_holdout_writer_and_runner_have_distinct_pairing_rules(self):
        for slot, model, green, code in (
            ("holdout-writer", "Sol", "Sonnet", 0),
            ("holdout-writer", "Opus", "Sonnet", 1),
            ("holdout-runner", "Opus", "Sonnet", 0),
            ("holdout-runner", "Opus", "Opus", 1),
        ):
            with self.subTest(slot=slot, model=model, green=green):
                result = run(slot, model, "--red-author", "Sol", "--green-author", green, "--json")
                conflicts = json.loads(result.stdout)["pairing_conflicts"]
                self.assertEqual((result.returncode, [item["id"] for item in conflicts]),
                                 (code, ["holdouts"] if code else []))

    # why: The UI fidelity reviewer must be independent of the builder.
    # catches: treating the fidelity seat as advisory even when the reviewer built the UI.
    def test_fidelity_rejects_builder(self):
        allowed = run("ui-fidelity", "Neon", "--green-author", "Sol", "--json")
        blocked = run("ui-fidelity", "Neon", "--green-author", "Neon", "--json")
        self.assertEqual((allowed.returncode, blocked.returncode), (0, 1))
        self.assertEqual(json.loads(blocked.stdout)["pairing_conflicts"][0]["id"], "ui")

    # why: Typos must fail before they can hide an authorship conflict.
    # catches: accepting an unknown author as independent.
    def test_typo_in_pairing_name_is_usage_error(self):
        result = run("green", "Sonnet", "--red-author", "Sonet")
        self.assertEqual(result.returncode, 2)
        self.assertIn("invalid choice: 'Sonet'", result.stderr)


if __name__ == "__main__":
    unittest.main()
