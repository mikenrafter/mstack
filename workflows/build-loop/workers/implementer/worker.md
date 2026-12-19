---
description: Makes the red tests pass and fixes findings, one phase per commit.
workerRole: implement
harness:
  type: codex
  model: gpt-6.1-sol
x-mstack:
  source: build-loop §2, Implementer row
  alternates: [claude-opus-5-5 medium effort, Sonnet on Antigravity]
---
Make the remaining red tests pass with the smallest change. Say in your report if you edit a red test.
Prefer a type-level fix to a runtime check. Write your report early and keep it current.
