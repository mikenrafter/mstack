# build-loop reference: dequirked runs (§7)

Owner, 2026-12-03: "I mean the full quirk fixing apparatus, not just the brief lines. Full intervention."

A model run is **dequirked** when every entry in its quirks file (`quirks-sol.md` for Sol, `quirks-neon.md`
for Neon, the Sonnet section of `quirks.md`) that applies to the run's role has all of its response fields
carried out, not only its brief line. There are six layers. Each one is done, or marked N/A with a reason, in a
`<run>-dequirk.md` checklist kept next to the brief.

1. **Brief.** Every applicable brief line, plus the task-triggered injections from
   `mstack.research/unified-fields/sol-behaviour-map.md`:
   - a receipt row per requirement before any readiness claim (expected, observed, locator, pass/pending/failed);
   - the next authorized step, then stop after the verified terminal event;
   - the inherited baseline and the preceding owner decision, at entry;
   - what changed and what is still open, after a correction;
   - one inspected tool receipt before a repeat call;
   - for reviews: `contract`, `observed`, `consequence` and `required_for_bar` on material findings.
2. **Detectors armed.**
   - A vigil hold item with the agentpace P80 as `expect_s`.
   - The build host named in the brief (Boat), and `/` free space checked when the run ends.
   - For reviews: at the first `item overdue`, read the child once for its `VERDICT:` line.
3. **Gates (strength 3) wherever one exists.** Slice gate or tq gate, sealed holdouts, pr-body-check, and a
   style-comparison test for any look Sol builds. A brief line never stands in for an available gate.
4. **Routing (R).** PR bodies, copy and other format-bound text, UI-fidelity judgement, mock-ups and the press
   release go to a non-Sol model. A Sol reviewer never reviews a Sol-authored diff under the same bundle.
5. **Orchestrator acceptance.** Before accepting the result, check every checklist and receipt row the run returns
   against the artifact itself (SHA, test output, file). Record each reimplementation that review pulls back. A
   "done" without receipts is not accepted.
6. **Scoring.** Log each quirk event, one JSON line per event, to
   `mstack.research/dequirk/quirk-events.jsonl`: run, model, role, quirk, trait, level 0–5, layer that caught it,
   locator. Check role tolerances (`quirks.md` field tags) at each retro. Escalate in the order given there.

Test (owner, 2026-12-03): every Sol dispatch from now on has a `<run>-dequirk.md` with all six layers ticked or
N/A with a reason, and at least one event line in quirk-events.jsonl (level 0 when nothing happened). The retro
checks this for every Sol run in its scope.
Run `scripts/dequirk-check <brief> --model <model> --role <role> [--ui] [--format] [--injections <ids>] [--verbose] [--checklist <run>-dequirk.md [--final]]` before every dispatch to a model with a quirks file (to get the phrases, run `scripts/dequirk-check --print --model <model> --role <role> [--ui] [--format] [--injections <ids>]`). The check exits 1
when an applicable brief line or injection is missing, or the brief has no `Effort:` line naming the effort its
delegation sets (B6, [handoff](handoff.md)).
