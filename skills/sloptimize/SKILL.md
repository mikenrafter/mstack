---
name: sloptimize
metadata:
  emoji: "⚡"
description: >-
  Use when the owner requests lossy two-pass performance optimization, with
  Neon exploring aggressive changes and Sol selecting or distilling a small
  measured result while preserving correctness and applicable visual fidelity.
---

# Sloptimize

Before measurement, the orchestrator freezes the baseline commit, workloads,
host/device, build mode, measurement harness and acceptance contract.
Read [Run contract](references/run-contract.md) in full to define the metric,
units, direction, scope, thresholds and validation for this run. Target is the
ambition; victory establishes an exploration win; final bounds the acceptable
selected/distilled result. Target is reported, not a mandatory acceptance gate.
The original 2/4/6 ms rendering figures are an example, never universal defaults.

Neon explores. Sol selects or distils. The orchestrator owns measurement and
evidence. Keep exploration on a disposable branch. Neon commits one idea at a
time with before/after measurements, workload names and trade-offs. Preserve
failed experiments and their reasons in the journey file.

Measure baseline, exploration and selected result with the same harness and
configuration. Use the frozen minimum run count, default five, after identical
warm-up. Save every run and aggregate as the contract specifies, separately for
each workload. For frame measurements, preserve each run's p95 and report the
median p95 per scene. Fix relevant seeds, inputs, resolution, camera and animation
timestamps. Record thermal conditions and run order; repeat comparisons affected
by drift. Never aggregate away a failing workload.

Sol starts from the baseline and selects or rewrites useful ideas. Apply the
frozen changed-line cap and retained-improvement minimum, defaults 30% and 60%.
Changed lines are additions plus deletions from `git diff --numstat BASE RESULT`,
using identical options and scope. Count all tracked implementation changes,
including assets; agree on a separate size measure before exploration when
binary changes defeat line accounting. Do not inflate exploration's diff to
increase the allowance. Retention uses improvement in the selected metric and
direction; a zero or negative exploration gain fails, as the run contract defines.

Freeze affected module/directory paths and their baseline text-line denominator
before exploration. Final net growth strictly below the frozen threshold,
default 5%, waives the changed-line cap. Explicitly judge legibility and needed
flexibility instead. Exactly 5% with defaults retains the cap. All other victory,
final, retention, correctness and applicable fidelity checks remain. Read the
run contract for the calculation and missing-baseline handling.

Accept the exact explored commit verbatim when it meets the applicable checks.
The growth waiver can permit 100% of exploration's changed lines. Do not force
a rewrite to manufacture a distinct final SHA. Any changed commit needs its own
measurements and approvals.

For Android action windows, consider adbtop alongside the harness. Read the
[performance inventory](../../docs/tools.md#performance) for adbtop, vidin and
capture prerequisites; retain unsupported-metric reasons.

Require a fresh Concept Auditor to compare baseline/candidate code for semantic
equivalence. For visual output, also capture baseline goldens before changes,
then matching exploration and selected captures for every scene and meaningful
state, including motion and interactions. Read
[Fidelity insurance](references/fidelity.md) in full for disjoint reviews and
sealed artifact approvals. The Visual Director sees only captures, without code,
notes or timings; for animation it loads `vidin` and reviews identically seeded
and timestamped videos alongside stills. Nonvisual workloads mark visual review
not applicable with a reason; they still need correctness and semantic review.

Bind verdicts to exact commit SHAs and SHA-256 hashes of reviewed code/artifacts
and the frozen contract. The orchestrator verifies the seals before acceptance.
Repair and remeasure the actual accepted commit after a failed check or change.

Report evidence paths and exact commits, then one row per workload:

| Workload | Metric/unit/direction | Baseline | Exploration | Selected | Retention | Victory/final verdicts |
|---|---|---|---|---|---|---|

Also report target attainment, all run values, scoped baseline/final line totals,
net growth, cap/waiver and legibility/flexibility judgments, changed-line totals
and ratio, correctness and applicable fidelity verdicts, rejected ideas and
unresolved failures. Keep the baseline when no candidate meets the contract.
