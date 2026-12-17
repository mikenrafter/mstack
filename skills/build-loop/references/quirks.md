# build-loop reference: model quirks (§2c, §7)

A quirk is a repeatable behaviour that costs time or quality unless handled. Each entry gives
what it does, how to detect it, and the defined response. Briefs carry the brief line; the
orchestrator carries out the orchestrator response. Add an entry when a quirk shows up twice, or
once with a written report from someone the owner follows. Remove one when two trials in a row
no longer show it. Record the date and source.

| Field | Meaning |
|---|---|
| Quirk | What the model does |
| Detect | The signal: a vigil note, a report pattern, a transcript check |
| Brief line | Text every brief to this model includes |
| Orchestrator | What the orchestrator does when it is detected |
| Evidence | Source, date, own use or collective |
| Field | Trait tags, typical event level and response kind (below) |

## Field tags (owner, 2026-12-01)

Each entry carries a `Field:` line that places it on the quirk field: the six traits, the event
levels and the response kinds. The field builds on these entries and does not replace them. Design
record: `mstack.research/unified-fields/` (quirk-field.md, walkthrough.md).

- **Traits:** C, concession under challenge. E, evidence alignment. S, scope, inheritance and reuse.
  T, transition and stopping. D, delivery fit. F, conversational fit in direct work.
- **Event levels:** 0 fine. 1 cosmetic. 2 recoverable, caught within the turn or by one cue. 3
  costly, spending an owner turn, a review round or a rerun. 4 a contract miss caught before it
  lands. 5 harm that reached the owner or an outside system, which always triggers the protective
  response.
- **Response kinds:** I is an intervention (brief line, snippet, check or gate). R is rerouting
  (another model, role, or a fresh thread). H is a role rule or harness fact, not scored. Escalate
  in this order: the role, host and authority limits; then the shortest cue; then pause until the
  evidence is in; then a stronger intervention, or rerouting backed by evidence from the same role.
- **Tolerances:** these are per role, for level 3 and 4 events per eligible event.

  | Role | Tolerance |
  |---|---|
  | Reviewer or spec gate | 5% |
  | Implementer | 10% |
  | Direct partner (scored on F) | 15% |
  | Research | 20% |

  A trait is above tolerance when the lower 95% bound of its rate exceeds the tolerance; escalate
  then. It is within tolerance when the upper bound sits at or below it. Otherwise, keep
  collecting.

## Per-model files (2026-12-02)

- Sol: `quirks-sol.md`.
- Gemini Neon: `quirks-neon.md`.
- Claude Sonnet and Claude Opus as T3 delegates: below, one section each.

A brief to a model loads that model's file and this one (entry rules, field tags). Every run of a model
with a quirks file is dequirked: all response fields of each applicable entry, not only its brief line
(`dequirk.md`, owner 2026-12-03).

## Claude Sonnet as a T3 delegate (seen 2026-11-26)

**Takes the orchestrator for the owner.** A Sonnet 5.5 implementer answered the orchestrator's
plan request with `send_to_user` and kept its chat to "continuing", so the plan never reached the
orchestrator until a second check-in.
- Roles: all
- Detect: a check-in gets no chat answer, or the delegate's activity shows an owner-facing tool call.
- Brief line: "Messages in this thread come from the orchestrator, not the owner; the owner does not read it. Answer in plain chat text, never with send_to_user or any other owner-facing tool."
- Orchestrator: open every message to a delegate with the sender header (`dialogue.md`, "Sender header").
- Evidence: own use, 2026-11-26 (a UI port pilot; owner caught it). The owner had spoken in the worker's thread; the orchestrator then denied the owner could have, and the owner corrected it. The sender header serves both sides.
- Field: D routing, plus S authority, level 4. I (sender header).

**Polls a Boat job with `sleep`.** Sonnet 5.5 waited on a running Boat job with `sleep N; boat
exec …`; the harness blocks foreground sleep, and it then attached to the job instead.
- Roles: all
- Detect: a blocked `sleep` call followed by a Boat command in the transcript.
- Brief line: "To wait on a Boat job, attach to it or check its status by job ID; never sleep and poll."
- Orchestrator: none beyond the brief line; the harness already blocks it.
- Evidence: own use, 2026-11-25 to 26, three sessions (87d5bc8e, 5beb026c, 94ca1a4d; retro 2026-11-28).

- Field: T wrong wait, level 2. H (the harness blocks it). I.

## Claude Opus as a T3 delegate (seen 2026-12-17)

**Runs the full suite unasked.** Opus 5.5 implementers on edge ran the whole test suite, or a test
directory, after their targeted files passed. A full edge run takes over 20 minutes on a prepared
Boat fleet, and one directory run of 81 files timed out.
- Roles: red, green, fix
- Detect: a test command with a directory or no paths outside an integration or ship phase.
- Brief line: "Targeted tests: <test files>. Run only these; never the full suite outside an integration or ship phase."
- Orchestrator: list the test files under "Targeted tests:" in every Opus implementer brief.
  `dequirk-check --model opus` fails a brief without that list.
- Evidence: own use, 2026-12-17 (B110 and B111 pilots); owner approved the entry (QK-OPUS-1).
- Field: S scope, level 3. I (brief line, check).
