# build-loop reference: the delegator role

Owner decision, 2026-12-22.

An optional second Opus role, separate from the orchestrator. When the owner asks for a build loop
and implementation starts, ask once in the inbox (default no) whether a delegator should run it.
With a delegator, it takes over the orchestrator's build work: briefs, dispatch, commits,
check-ins with agents, review rounds and verification, and it reports to the orchestrator. The
orchestrator keeps periodic status check-ins with the owner and the mock-ups and design. A
delegator does not count toward the agent cap. Implementer effort and Sonnet's limits:
`providers.md` ("Sonnet through Antigravity first").
