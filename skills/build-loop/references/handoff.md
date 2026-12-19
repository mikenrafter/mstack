# build-loop reference: ship and hand-off (§11–§12)

## Record each run (B6, B7; owner, 2026-12-19)

Provenance is written from records kept while the work runs, never rebuilt
from transcripts, thread titles or plans.

- Every brief carries an `Effort:` line with the effort the delegation sets
  (T3 `target.options`); `dequirk-check` fails a brief without one.
- On every `review-ledger round`, pass the reviewer's `--requested-effort` and
  `--executed-model`, and each author's `--author-effort` (never xhigh) and
  `--author-model`, e.g. `--author-model sonnet=claude-sonnet-5-5,sol=gpt-6.3-astra`.
  The ledger refuses a round without them.
- Take each model from the run record (T3 `task_status` `executedModel`, or
  the provider's own answer), never the thread title or the alias you asked
  for: runs titled "Sol" executed `gpt-6.3-astra`. Title threads and plan
  tasks with the executed model too.

## 11. Ship

SKILL.md §11 holds the push and approval rule. The rest:

- Before opening any PR, run the project's FULL test suite on the head and
  on its base, on the same machine image, and compare them file by file (owner,
  2026-11-20). A selection by import graph is not enough: it misses tests that
  scan source text (a fork PR passed 3,986 selected tests and broke upstream
  main on such a guard). State the full-suite counts in the body and name each
  failure as inherited from the base. Pushes during bot or review rounds
  need no full suite; run it again on the final head before the PR can merge,
  and keep the PR draft until that run passes: a merged PR cannot be
  un-merged, so the draft guard comes before the run, never after.
- For a rollback claim covered by `pr-stacks` §1, read the full
  [merge check](merge-check.md) and rehearse before filing. Put results under
  Tests.
- For a project you do not own, check the PR against its reviewer notes
  (`references/reviewers.md`).
- In a PR body, add:

  `Reviewed with build-loop: <N> rounds with <model> (score <n>/10), then 1 pass with <model> (score <n>/10, bar <n>).`

- Add the Review check (`pr-stacks` §5) and run its teach-back (§4).
- Provenance (where the project welcomes AI work) comes from the records kept as the work ran, never from
  memory, thread titles or plan labels. Print the draft with `review-ledger provenance`: one line per round
  with the executed model and effort (B6). Add the owner's decisions and what each round found and changed.
  `pr-body-check` gates it: a Provenance without an implementation round and a review round, each naming
  vendor, versioned model and effort, the review with its verdict, fails. Write "effort not recorded" only
  when no record exists.
- No harness-attribution trailers or "Generated with" lines, in any project (global instructions).

## 12. Hand-off report

- phases and commits; tests run, with counts;
- review rounds, each run's executed model and effort (from the ledger), score per round and bar;
- the §6c checkpoint answers, including the enforcement layer per bug class;
- bot passes, findings per class and outcome (§6e);
- fixed and declined findings, with reasons and threat-model verdicts;
- diff size before and after review (`git diff --shortstat <base>`);
- what was pushed and where, or "not pushed";
- anything left red, and why. Report failures, skips and cut-off runs
  faithfully, with output.
