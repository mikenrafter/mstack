# Independent oracle brief

Use after the repeated-mechanism trigger in `review-v2.md`, Step-back.
Fill in the spec, public API, ownership history, and concrete test command.

```text
[from: orchestrator (<model>, thread <id>) · to: independent oracle author · not the owner]
Reply in chat only. Never vigil orchestrator mode. Do not delegate or push.

Your model: <model>, different from all implementation/fix authors <models>
and the next reviewer <model>.
Worktree: <path>. Branch: <branch>. Commit only <new test file>.

Write an independent property/reference test from <spec path and sections>.
You may read only <public API declarations> to call the implementation.
Do not read implementation internals or implementer-written tests.
Build your own small reference model from the spec; do not copy production helpers.

Cover <operations, transitions, missing inputs and boundaries>.
Check <spec-derived invariants>. Use seeded histories and print the seed and
smallest concrete failing history, expected result, and actual result.
List spec ambiguities without inventing an expected answer.

Run <focused test command>. A failure against production is a valid result.
Commit the test unchanged even if it fails, and report its SHA and failures.
The implementer merges it and must pass it unedited. On disagreement it stops
with the concrete history; genuine spec ambiguity goes to the owner.
The implementer's own property test never counts as this oracle.
```
