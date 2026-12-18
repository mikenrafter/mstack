# build-loop reference: line counts

Every line count uses [checkset](https://github.com/mikenrafter/checkset), which owns
`scripts/core_lines.py`. mstack keeps compatibility wrappers for one release; install
`checkset` on PATH. `review-ledger` calls `checkset core-lines --base A --head B --json`
for an exact fix interval. PR size, comment density and structure use the same counter.
A second counter is a finding.

## What it counts

- **Paths**, first match wins: fixture data (never counted), test file (its code lines are test
  SLOC), generated file or catalogue (never counted), documentation (added lines; deleted lines earn nothing), source
  (line by line), anything else (non-blank added lines count in every budget).
- **Lines** in a source file: code, comment or blank; a blank line is in a body when it sits inside
  a method or class. Co-located tests (a Rust `#[cfg(test)]` item, Python doctest lines) are test
  lines.
- **Core lines** are added code lines. Comment and blank lines are not core; they earn credits:
  every 2 added comment lines take 1 off, every 3 added blank lines inside a body take 1 off,
  never below 0 (owner: "every 2 comment lines count as -1 lines of core code").
- **The parser is a heuristic.** Brace languages (Dart, Kotlin, TypeScript/JavaScript, Rust, Java,
  Swift, Go, C family) skip strings and comments and classify each `{` by its header: class-like
  keyword, a balanced `name(...)` that is not a call or control keyword, or a named arrow function.
  Python uses `def`/`class` indentation; docstrings are comments. Shell and Nix use `#` comments and
  have no bodies. Other files count every non-blank line as code.

All budgets and JSON reports use `Count.credited_core()`. After source credits, subtract up to
the configured `doc_credit` added documentation lines, floor at zero, then add non-source lines.
The credit and PR caps live in [checkset/scripts/pr_size_limits.json](https://github.com/mikenrafter/checkset/blob/main/scripts/pr_size_limits.json).
Raw counts and credits are reported separately.

Test: 240 code lines, 100 comment lines, 50 added doc lines and 20 config lines count
160 credited core lines: 240 - 50 - 50 + 20. Documentation cannot offset config lines.

## Fix-round budget (review-ledger, schema 2)

A fix round is the change between a round and the one before it in the same phase and approach.
It may add 200 credited core lines per critical finding it answers: open or fixed findings of
severity blocker or should that are not `needed for bar: no`. Tests, fixtures and generated files add no core lines. Added docs earn the shared capped credit;
non-source additions count in full.

- **Soft cap** (owner, SB 7): an over-budget round is recorded with a warning, never refused. It
  is **large**, and that review ends one round early ("which then ends that particular set of
  reviews one around earlier").
- **Exempt** (owner, SB 3): the first round of a phase and the first round after a step-back
  (`new-approach`), which is meant to reshape the PR. Pilots keep their schedule; the warning
  still prints.
- `next` measures fixes already committed at the repo's HEAD, so it names the shortened schedule's
  reviewer before the review runs. Each round stores its `fix` counts.

| Schedule | Usual | After a large fix round |
|---|---|---|
| Sol, Opus or Neon | rounds 1-2 | round 1 |
| Fable | round 3 | round 2 (if the large round is round 2; later, round 3 stays) |
| STEP-BACK | after 3 rounds on an approach | after 2 |
| After a pivot | rounds 4-5 | rounds 3-4 |
| STOP-STUCK | after round 5 | after round 4 |

Test: one critical finding and a 250-line fix: round 2 is accepted with a warning, Fable reviews
it, and a below-bar round 2 goes to STEP-BACK.

## Evaluation

B (counter and budget), C (schedule) and D (`comment-density`) are an adoption on trial, reviewed
at each Friday practice digest for four weeks (owner, SB 3a). Record what each changed: rounds
saved, fixes split, density errors and whether they were worth fixing.
