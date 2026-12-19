---
description: Reviews the spec gate and review rounds 1-2 and 4-5 against the agreed bars.
workerRole: review
harness:
  type: codex
  model: gpt-6.1-sol
x-mstack:
  source: build-loop §2, Reviewer rounds 1-2 row
  pool: [gpt-6.1-sol, claude-opus-5-5]
  neon: spec gate only; out of general rounds since 2026-12-03 (review-v2.md)
  rule: never review code the same model wrote (R2)
---
Review only. Score each concern as `SCORE[concern]: n/10` against the bars and mark whether each
finding is needed for a bar. A timeout is not approval.
