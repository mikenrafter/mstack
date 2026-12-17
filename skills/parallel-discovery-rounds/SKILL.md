---
name: parallel-discovery-rounds
metadata:
  emoji: "🔀"
description: Run parallel reasoning or implementation tracks in short independent rounds and relay targeted findings through one handoff agent. Use when the owner asks for timed rounds, independent approaches, or periodic cross-track notes.
---

# Parallel discovery rounds

Use parallel approaches to advance one deliverable. Keep the differences
between approaches only where they help uncover mistakes or find alternate
solutions. Rank findings by evidence and effect on the deliverable.

## Start the work

- Define the outcome, the shared starting inputs, each track's approach,
  and a common way to check results. Preserve any required provenance
  isolation. Share only evidence each recipient is allowed to see.
- Use the owner's cadence. If they leave it open, start with 15-minute
  windows and schedule a review after three rounds. Record setup separately
  so a slow import does not look like slow analysis.
- Assign a separate workspace and a named note to each track. If the
  owner requests a baseline, preserve its method across handoffs.
  For an untyped analysis baseline, peers' leads can guide investigation
  after the first round while the baseline database stays untyped.
- The first round starts with only the agreed common inputs. Ask agents
  to write findings as they go. Each finding needs the claim, the evidence
  path or reproduction command, and what remains uncertain. Agents that
  finish early should record results and return.

## Exchange findings

1. At the cutoff, copy the available notes into a round snapshot and pin
   them by hash. Mark missing or incomplete notes explicitly. An active
   track can keep working in its own workspace.
2. Give one handoff agent the snapshots and the shared outcome. It should
   merge duplicates, flag conflicting claims and rank leads by how much
   they can unblock. It writes one short digest per receiving track,
   including evidence pointers, uncertainties, and its highest-value next
   checks. Preserve evidence of failure and dissent.
3. Give each worker its own previous checkpoint and its targeted digest
   using the framework's supported delegation mechanism. The digest
   should be enough to act. Open full sibling notes or logs only when
   needed to verify a specific claim. Keep each track's approach and
   existing work intact.
4. Start the next timed window when the follow-up briefs are issued.
   Record the brief, checkpoint time, available snapshots, and new
   results. One cutoff event per round is enough.

## Finish the round series

At the agreed review, identify what passed shared checks, which
approaches added unique evidence, and what remains to implement or
verify. Integrate the grounded result through the normal project gates.
Carry over competing hypotheses only if they still affect the next
decision. When models, inputs, or tools differ, report those differences
alongside timings. Do not infer a speed ranking from an uncontrolled
comparison.
