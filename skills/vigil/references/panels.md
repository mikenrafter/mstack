# Panels: agentpace, workq and review-ledger

**Bring the panels up to date before any compaction** vigil asks for, going cold or not
(owner, 2026-12-17): workq items, review-ledger, the agentpace plan and vigil holds. vigil, agentpace
and workq are usually all active, review-ledger often. Keep an old panel that still applies rather
than removing it. Test: before the `/compact` is queued, every workq item touched since the last
compaction shows its current state, the agentpace plan records the finished runs, review-ledger rows
for closed findings are resolved, and no panel that still applies was removed.

**Update all three panels at least hourly too** (owner, 2026-12-28: "update all of the panels …
agentpace, workq and review-ledger. Make vigil remind the agent to do this before compaction and at
least once per hour."). Republish each panel from the orchestrator's own thread, since a panel shows
where it was published. Record review rounds in review-ledger as they happen; reports alone leave
its panel empty. Then `touch ~/.local/state/vigil/panels-updated`. The `panels-fresh` advisory reads
that stamp and names the panels on every keepalive result, more urgently after 60 minutes. Test:
every keepalive result carries a panels line, which says "last updated N min ago … bring … up to
date" whenever N ≥ 60. Before any `/compact` is queued, all three panels show the current state:
workq item status, the agentpace plan's latest run, and the review-ledger's last round.
