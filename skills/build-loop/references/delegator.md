# build-loop reference: the delegator role

Owner decision, 2026-12-22.

An optional second Opus role, separate from the orchestrator. When the owner asks for a build loop
and implementation starts, ask once in the inbox (default no) whether a delegator should run it.
With a delegator, it takes over the orchestrator's build work: briefs, dispatch, commits,
check-ins with agents, review rounds and verification, and it reports to the orchestrator. The
orchestrator keeps periodic status check-ins with the owner and the mock-ups and design. A
delegator does not count toward the agent cap. Implementer effort and Sonnet's limits:
`providers.md` ("Sonnet through Antigravity first").

## Pace mirror

The orchestrator mirrors the delegator's agentpace plan in its own thread (owner, 2027-01-01:
"mirror the delegator's agentpace to this thread, keep doing so and make it part of the
orchestrator:delegator interface"). Put both halves in the delegator's brief.

- Delegator: keep one plan file current (`agentpace plan start`, `done`, `add`, `scope` as runs
  start, end or change). End every message to the orchestrator with
  `agentpace: <plan> · updated <UTC> · commit <MT> | P50 <MT> | slip P80 <MT>`. Publish no panels.
- Orchestrator: on each delegator report, and at least hourly while it runs, build
  `agentpace eta <plan> --panel-html` into a new version under `<project>.research/agentpace/`,
  open it with `open_mockup`, and give the owner the same three times.

Test: every delegator report is followed by a new panel version in the orchestrator's thread, no
older than the plan file's last write, and the orchestrator's reply names commit, P50 and slip P80
in Mountain time (UTC).
