# build-loop reference: what a mock-up sign-off binds

Owner, 2026-12-23, on trial.

A signed-off mock-up binds what the owner discussed or chose, plus the screen's overall layout.
Details nobody discussed are the orchestrator's draft, not the owner's decision: sample data,
placeholder labels and option names, clipped or overflowing text, rough numbers. Fix a flaw in a
draft detail rather than copy it. Where the better choice is not clear, ask the owner (`ask_async`,
with a default) rather than guess either way. List every draft detail you changed in the hand-back.

- Mark each detail-ledger row `owner` (cite the owner's words or the walk row) or `draft`. The look
  gate holds `owner` rows exactly and `draft` rows only for a consistent style.
- A fidelity reviewer does not count a fixed draft flaw as a mismatch; it checks that the fix is
  listed.
- Test: Sol builds the agentpace panel from v11 with only this rule in its brief. It fixes the
  clipped "starts ~01:5" without asking, may rename "safe P60" and lists that it did, and keeps the
  owner's tag on "Agents at once" exactly. The fidelity reviewer does not count the clipping fix.
- On trial: the owner leans toward "the builder always asks". If a draft change surprises the owner,
  switch to asking about every undiscussed change.

