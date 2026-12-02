# Tests as fields (work in progress)

This is an early idea, not a method yet. A test usually checks one state at one moment. I want tests to
describe how a system responds when its conditions change: which states it falls into, what pushes
it there, and whether it comes back within its contract. Barry O'Reilly's residuality theory, the
study of what survives a disruption, is the starting point.

The working vocabulary:

| Word | Inside a component | Across the codebase's history | In the world around it |
| --- | --- | --- | --- |
| State | Runtime values and pending work | Revision, dependencies, open bugs | How the software and its surroundings operate |
| Force | Inputs, timing and faults | Edits and dependency changes | Outside changes, such as a maintainer leaving |
| Attractor | A runtime state that keeps returning | A bug mechanism that keeps recurring | An operating pattern reached through different disruptions |
| Cascade | A fault's downstream effects | A change spreading across components | A disruption setting off a chain of failures |
| Return | Recovery within the contract's limit | Restoring the contract and watching for recurrence | Keeping or regaining the purpose under changed conditions |

The first experiment pairs a conditional test with an independent check that it really reaches the
state it claims to test, and that it catches a broken guarantee there. Test Quest's `# reaches:`
notes and hidden tests are the first small pieces of this. A parallel six-trait field (concession, evidence,
scope, stopping, delivery, conversation) describes how a model behaves under challenge; see the
field tags in *[quirks.md](../skills/build-loop/references/quirks.md)*.

Status: design notes are private while the idea settles. This page will grow as experiments land.
