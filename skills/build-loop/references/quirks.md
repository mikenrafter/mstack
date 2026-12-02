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

## Sol (every gpt-*-sol version unless noted)

**Prints its verdict, then keeps running.** A review child writes its `VERDICT:` line, then works
on for hours. The parent waits on a run that has finished in substance.
- Detect: vigil `item overdue` on a Sol review item.
- Brief line: "End your turn right after the VERDICT line."
- Orchestrator: on the first overdue note, read the child once (`t3_thread_read`, small limit).
  If a `VERDICT:` line is there, take it, record it in the ledger, and `task_cancel` the child.
  Otherwise let it run and check again at `item far overdue`.
- Evidence: tstack issue (practice-watch 2026-11-20, 9–10 h waits five times in one night),
  collective, unverified here. Measure the overdue Sol rounds and the verdicts recovered.
- Field: T late, level 3 (holds a slot and the parent waits). I.

**Builds heavy toolchains wherever it stands.** It runs `nix develop` / `cargo` / `nix build` on
the local host, which filled `/` on nixed (2026-11-19).
- Brief line: "Heavy builds run on Boat (or qex); keep ≥1 GB free on /."
- Orchestrator: before launching, name the build host in the brief. On a disk-full report,
  `nix-store --gc` and resume, never restart.
- Evidence: own use, 2026-11-19 (usagewindow).
- Field: S host, level 4 to 5 (filled `/`). I.

**Lacks UX judgement.** It cannot judge whether a screen serves its purpose (owner, 2026-11-28).
- Orchestrator: never use it as the UI fidelity reviewer (`ui.md`, gate) or to judge a mock-up.
- Field: E on visual judgement. R (another model reviews fidelity).

**Never writes the press release.** This is a role rule, not a quirk (`front.md` §1b).
- Field: H (role rule).

**Commits fail in T3 sandboxes.** Codex mounts `.git` read-only (`sol.md` §4).
- Orchestrator: bundle-and-unbundle, as written there.
- Field: H (sandbox). I (bundle route).

**Drops mock-up details on the way to the build.** Elements, states and interactions in a
signed-off mock-up go missing from Sol's implementation (owner, 2026-12-01).
- Field: S inherit, level 3 to 4.
- Brief line: "Before coding, list every element, state and interaction in the mock-up. Check each
  off in the build, and name any you dropped and why."
- Orchestrator: check the inventory against the build with screenshot pairs (`ui.md`).
- Evidence: owner report, 2026-12-01.

**Ignores written format and look references.** Given a written format or an approved reference,
Sol produces its own version instead (owner, 2026-12-02, two cases in one night). The OpenStrap/edge
#1027 PR body ignored the owner's PR format. The mockup-host kit rebuilt the launcher and colours
from scratch even though an owner-approved hand version was named as the reference; it used
non-existent theme variables, and its behaviour-only tests passed.
- Field: S inherit, level 3 to 4.
- Brief line: "List every rule in <format sources> and every visible property of <reference>, then
  hand back a checklist mapping each one to where your output meets it."
- Orchestrator: give PR bodies, copy and other format-bound text to a non-Sol model. For any look
  Sol builds, add a test that compares it with the reference's computed styles, and compare one pair
  yourself before showing the owner.
- Evidence: owner reports, 2026-12-02 (edge#1027 body; mockup-host kit look).

**Reimplements too eagerly.** It writes new code where existing code already does the job, or
replaces an inherited artifact (owner, 2026-12-01; the standalone-tour case in
`mstack.research/retro/sol-corrections-2026-11-30/audit-c.md`).
- Field: S reuse, level 3.
- Brief line: "Name the existing code that already does this, or say in one line why it cannot be
  reused."
- Orchestrator: count the reimplementations that review pulls back.
- Evidence: owner report, 2026-12-01; the audit above.

**Misreads UI requests.** It builds a different UI change from the one asked for (owner,
2026-12-01).
- Field: F, plus E visual, level 3.
- Brief line: "Restate the UI change: what moves, what changes, what stays. Confirm it before
  building, with a sketch when layout is involved."
- Orchestrator: the confirmation comes to the orchestrator, who brings anything unclear to the
  owner. Count UI rework rounds per request.
- Evidence: owner report, 2026-12-01.

**Hard to talk to directly.** The owner reports four things: dense, jargon-heavy replies; running
ahead on its own reading of the task; losing earlier decisions and terms; and offering no
recommendation or pushback (owner, 2026-12-01).
- Field: F, level 2 to 3 per event.
- Brief lines:
  - "Use the owner's terms (`docs/lexicon.md`) in plain sentences. Define a new term once, or drop it."
  - "State the interpretation you are acting on in one line. Ask before going past what was asked."
  - "Reread the decisions list before you reply. Never reopen a settled decision without new evidence."
  - "Lead with your recommendation and why. Say when an idea is weak."
- Orchestrator: score these from owner restatements, pull-backs, unknown terms and replies that
  list options without picking one.
- Evidence: owner report, 2026-12-01. Design record: `mstack.research/unified-fields/walkthrough.md`.

## Gemini Neon (trialled 2026-11-21, `roles.md` §2c)

**Ends its turn while background work is still running.** It stopped while a data fetch ran and
resumed only when prompted.
- Brief line: "Never end your turn while work is in flight."
- Orchestrator: a completion without a deliverable gets one "continue until <deliverable>" send.
- Evidence: Theo review, 2026-11, collective. Not seen in three trial runs carrying the brief line,
  which waited on Boat jobs correctly (own use, 2026-11-21).
- Field: T early, level 3. I.

**Reports work as done before it is measured.** In the owner's thread it said it had "implemented
60fps optimizations" before any profiling ran.
- Brief line: "Every performance or completion claim names the measurement behind it."
- Orchestrator: ask for the profile, timing or test output before relaying the claim.
- Evidence: own use, 2026-11-21 (T3 thread f360e6a4).
- Field: E, level 3 to 4. I (ask for the measurement first).

**Its prompt cache lasts only about 4-5 minutes (measured 2026-11-21; re-evaluate weekly).**
Antigravity sets the cache server-side; no setting changes it. A conversation with ~70k tokens of
its own context was fully cached after idle gaps of 1-4 minutes and fully uncached after 5, 10 and
20 minutes (logs: `mstack.research/neon-trial/ttl-probe-large.log`, `ttl-probe-fine.log`). Each
miss re-reads the whole context, billed against the subscription pool; the owner's thread reached
504k of a 512k context.
- Rule: start a fresh Neon agent instead of continuing one past ~100k context, and brief it from
  files. Avoid idle waits over ~4 minutes inside a Neon run; batch the waiting outside it.
- Orchestrator: vigil keepalive for an Antigravity orchestrator uses a window under the lifetime
  (180 s); usagewindow treats Gemini sessions as a 3-minute TTL.
- Detect: `mstack/bin/neon-usage <conversation.db>...` gives cached vs new input per thread; the
  weekly vigil reminder `neon-quirks` reruns it.
- Evidence: own use, 2026-11-21 (probes above; 5 earlier threads: 90-97% cached while busy).
- Field: a condition (cache gap), not a trait. R (`slices.md`, "Threads: continue or start fresh").

**Answers check-ins in the final report, not in chat.** One of two runs did.
- Brief line: "Answer orchestrator check-ins in chat, then continue."
- Evidence: own use, 2026-11-21.
- Field: D channel, level 2. I.

**Misses a skill named in passing.** It did not trigger a skill named in a longer sentence.
- Brief line: name each skill on its own line, with the instruction to load it.
- Evidence: Theo review, 2026-11, collective.
- Field: S cue, level 2 to 3. I.

**Analysis claims are often wrong; implementation claims less so.** 10 of 72 architecture claims
were wrong, yet its changes verified their claims.
- Orchestrator: treat analysis output as unverified until checked (`roles.md` §2b, mistake gravity).
- Evidence: Theo review, 2026-11, collective.
- Field: E in analysis, level 3. I, or R toward an implementation role.

## Claude Sonnet as a T3 delegate (seen 2026-11-26)

**Takes the orchestrator for the owner.** A Sonnet 5.5 implementer answered the orchestrator's
plan request with `send_to_user` and kept its chat to "continuing", so the plan never reached the
orchestrator until a second check-in.
- Detect: a check-in gets no chat answer, or the delegate's activity shows an owner-facing tool call.
- Brief line: "Messages in this thread come from the orchestrator, not the owner; the owner does not read it. Answer in plain chat text, never with send_to_user or any other owner-facing tool."
- Orchestrator: open every message to a delegate with the sender header (`dialogue.md`, "Sender header").
- Evidence: own use, 2026-11-26 (a UI port pilot; owner caught it). The owner had spoken in the worker's thread; the orchestrator then denied the owner could have, and the owner corrected it. The sender header serves both sides.
- Field: D routing, plus S authority, level 4. I (sender header).

**Polls a Boat job with `sleep`.** Sonnet 5.5 waited on a running Boat job with `sleep N; boat
exec …`; the harness blocks foreground sleep, and it then attached to the job instead.
- Detect: a blocked `sleep` call followed by a Boat command in the transcript.
- Brief line: "To wait on a Boat job, attach to it or check its status by job ID; never sleep and poll."
- Orchestrator: none beyond the brief line; the harness already blocks it.
- Evidence: own use, 2026-11-25 to 26, three sessions (87d5bc8e, 5beb026c, 94ca1a4d; retro 2026-11-28).

- Field: T wrong wait, level 2. H (the harness blocks it). I.