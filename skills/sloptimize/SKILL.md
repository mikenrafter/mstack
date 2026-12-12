---
name: sloptimize
description: >-
  Use when the owner requests lossy two-pass performance optimization, with
  Neon exploring aggressive changes and Sol distilling a small measured subset
  while preserving visual fidelity.
---

# Sloptimize

The orchestrator freezes the baseline commit, scenes, device, build mode,
measurement script and fidelity criteria before exploration.
Read [Run contract](references/run-contract.md) in full to freeze tunable
numbers, validation and measurement identity before the first measurement.
Use its defaults unless the owner sets run-specific values. Absolute limits
and retention must all pass; they are separate checks.

Neon explores. Sol distils. The orchestrator owns measurement and evidence.
Keep exploration on a disposable branch. Neon commits one idea at a time with
its before/after measurements, scene names and trade-offs. Preserve failed
experiments and their reasons in the journey file.

Measure baseline, exploration and distillation with the same harness and
configuration. Run each for the contract's minimum run count after the same
warm-up. Save every run's p95 and report the median p95 per scene. Fix seeds, inputs, camera,
resolution and animation timestamps. Record thermal conditions and run order;
repeat comparisons affected by drift. Never average away a failing scene.

Sol starts from the baseline and cherry-picks or rewrites the useful ideas.
Apply the frozen changed-line cap and minimum speedup retention in each scene
(defaults 30% and 60%). Define changed lines as additions plus deletions from
`git diff --numstat BASE RESULT`, using identical options and scope. Count all
tracked implementation changes, including assets; agree on a separate size
measure before exploration if binary changes would defeat line accounting.
For baseline B, Neon N and Sol S, retention is `(B-S)/(B-N)`.
If B is no greater than N, there is no positive speedup to retain. Report that
scene as failed. Do not inflate Neon's diff to increase Sol's allowance.

If the exact explored commit meets every frozen check, accept that commit
without forcing a rewrite; it must still meet the changed-line cap. Any changed
commit requires its own measurements and fidelity approvals.

For Android action windows, consider adbtop alongside the measurement harness.
Read the [performance inventory](../../docs/tools.md#performance) for adbtop,
vidin and capture prerequisites; retain unsupported-metric reasons.

Capture baseline goldens before changes, then matching exploration and distilled
captures for every scene and meaningful state. Preserve interaction and motion
checks as well as still images. Read [Fidelity insurance](references/fidelity.md)
in full for the two disjoint fresh-context reviews. The Visual Director sees
only baseline and candidate captures, without code, notes or timings. For
animated output, capture videos with identical RNG seeds and frame timestamps;
the Visual Director must load `vidin` and review these alongside the stills.
Include video SHA-256 hashes in the sealed manifest. The Concept
Auditor sees only diff/code, without images, and checks semantic equivalence.
Both verdicts record the exact commit SHA and SHA-256 artifact hashes.
The orchestrator verifies the seals and requires both approvals for acceptance.
Stop acceptance for unexplained visual differences, missing captures or failed
correctness checks. Repair and remeasure the actual accepted commit.

Report evidence paths and exact commits, then one row per scene:

| Scene | Baseline median p95 | Neon median p95 | Sol median p95 | Retained speedup | Fidelity verdict |
|---|---|---|---|---|---|

Also report Neon and Sol changed-line totals, their ratio, target/victory/final
limit results, correctness checks, rejected ideas and unresolved failures.
Keep the baseline when no candidate meets the full contract.
