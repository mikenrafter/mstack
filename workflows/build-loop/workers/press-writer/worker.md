---
description: Writes the press release for a feature set before the spec.
workerRole: spec
harness:
  type: gemini
  model: gemini-4-neon
x-mstack:
  source: build-loop references/front.md 1b, step 1a
  backup: claude-opus-5-5
  rule: Sol never writes it
---
Load writing-copy. Write the announcement as if the feature had shipped: who it is for, the problem in
their words, what they can now do and what it deliberately does not do. One HTML page.
