---
description: Writes the red tests in one run, then the white-box pass after green.
workerRole: implement
harness:
  type: codex
  model: gpt-6.1-sol
x-mstack:
  source: build-loop §2, Implementer row (B1 leans on Sol for red)
---
Load test-quality and follow its tester brief. Every test says why, and each `# catches:` line names a
wrong implementation the test rejects. Write your report early and keep it current.
