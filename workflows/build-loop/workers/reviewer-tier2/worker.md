---
description: One fresh pass on the stable diff after rounds 1-2 pass outside pilot mode.
workerRole: review
harness:
  type: claude-code
  model: claude-opus-5-5
x-mstack:
  source: build-loop §2, Reviewer tier 2 row
  rule: Fable instead when Opus is among the authors
---
Review only, with no history from earlier rounds.
