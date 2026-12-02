# agentpace

agentpace answers "how long will this take?" for agent work, from measured agent runs. It gives a P50, P80 and P90 range, and it states the human part (review, testing, decisions) on its own line instead of deriving it from agent time. I use my fork of [mohamedzhioua/agentpace](https://github.com/mohamedzhioua/agentpace). The fork adds plan state and reads vigil's ledger.

## What it replaces

Models estimate in human-team time, which overshoots agent work by two to five times. agentpace replaces that with ranges fitted to recorded runs, and a P80 I can hold a run to.

## How the build loop uses it

1. At the start of a deliverable, the orchestrator writes a plan: a JSON file of agent runs, machine steps such as suites and builds, and waits. Each task has a kind and a risk.
2. `agentpace estimate` returns the total as a P50, P80 and P90, plus the critical path.
3. It relays three numbers to me: a commit time a little under the median, the P50, and the slip line at P80. Research tasks are marked unreliable. It reports their historical range, and keep them out of the committed total.
4. After dispatching a run, it registers it as an item in the vigil hold, with agentpace's P80 as the expected time. A run that passes it raises an overdue note.
5. Finished waits land in vigil's ledger. The fork reads that ledger, closes the matching plan tasks, and scores each estimate against the actual time.
6. Suites and builds are recorded with `agentpace record`, so machine time has measured history too.
7. When I ask for an ETA, it answers from the plan's current state: what is done, running and left. Most ETA error comes from not knowing what remains or what changed in scope, so it updates the plan as work moves.

## Limits and status

It is not accurate yet. Between 2026-11-20 and 2026-11-27, only 8 of 373 runs had an estimate, and all 8 estimates were 4 to 25 times too high (every run finished early). The improvement is that the error is now a number I can watch shrink.

Estimates describe runs like the ones recorded. A cell with few or no recorded runs says so in a warning and widens its interval. An iteration build's estimate holds no review rounds, so the review loop gets its own line. Local history stays on my machine, and the fork ships no private training data.

## Repository

[github.com/mikenrafter/agentpace](https://github.com/mikenrafter/agentpace), a fork of [mohamedzhioua/agentpace](https://github.com/mohamedzhioua/agentpace). Code is MIT, and the upstream data keeps its own license.
