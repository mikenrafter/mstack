# build-loop reference: sliced red/green (structural round onward)

Policy since 2026-11-27 (owner). The design record, with the owner's decisions as they were made, is
`mstack.research/test-quality-core/slices/spec-draft.md`. Read this file before cutting slices for a
structural, hardening or release round, and paste the slice rules into the red and green briefs.

## Tools

| Tool | Does |
|---|---|
| `tq slice check N` | Red: in a scratch copy, `tq lint --since <base>` has no gating rows, each test fails on an assertion, and its notes are well formed. After green: every named mutant is killed, with one non-trivial flip per slice. Logs `gate` / `gate-ok`. |
| `tq mutants check` | Replays inline `tq-mutant` blocks or sidecar pins against clean and mutated trees; classifies each `trivial` / `non-trivial`. |
| `tq revert-check` | Applies a pin or revert in a detached scratch worktree, runs the restored test there, and compares the live tree before and after. Never `stash`, `reset`, `checkout` or `clean` in the live tree. |
| `slice-size check/record/tune` | Flags plans, logs sizes, proposes bands by model. |
| vigil `log:` item | `vigil hold add <hold> --for 'log:<slice log>?event=gate-ok' --label <slice>` ends when the gate passes. Never orchestrator mode for red or green. |

## When it applies (owner, 2026-11-27)

The structural round and later (hardening, releases). Pilots and other malleable work keep the batch
flow; their tests are thrown away with the design. tq still runs in every red gate, pilots included.

## Roles

| Role | Default | Does |
|---|---|---|
| Orchestrator | Opus | Holds project direction. Interjects about five minutes into each slice, settles disputes, keeps the journey |
| Red | Sol by default, Sonnet now and then (B1); one thread kept for the whole feature | Writes each slice's tests and pinned mutants, runs the slice gate itself, reads each finished green slice, does the white-box pass |
| Green | The other model | Implements one slice at a time; reads the slice log; may add notes to it |

Sonnet counts toward the Claude cap. Sol does not.

## The slice loop

A slice is 3 to 8 normal and 2 to 4 hidden tests (`holdouts.md`), plus the pinned mutants they
must kill, for one piece of behaviour: 2 to 5 methods across any modules, or up to 10 inside one
module. Trial band
(owner, 2026-12-04): each slice records test counts, methods, complexity kind, model versions and
review rounds; an out-of-band slice is flagged at planning. At a retro the tuner, pooled across kinds
and fresh per model version, proposes a band. Test: on the next sliced feature, every record has
those fields and the retro shows a proposed band with its sample count. Confirm each slice's scope with the owner before red starts. Scope added mid-slice
joins the running red and green agents' queues; with none running, it goes into
the next slice's red (owner, 2026-11-28).

Green-only slice: a pilot, `green-only.md`.

**The pipeline (owner, 2026-12-02; replaces "one slice ahead").** Red, green, the spec gate and the
reviewer run in parallel wherever the slots allow. One red thread and one green thread carry the
whole feature: red does not get a new session per slice or per pair.

1. **Red starts two ahead.** Red writes slices 1 and 2 back to back in its one thread, running
   `tq slice check` after each. From then on it moves one slice per green slice.
2. **Green starts at once.** Green starts slice N within 5 minutes of red's gate-ok for N (and the
   spec gate's pass, below). The orchestrator sends the go in green's thread the moment both land;
   nothing else may sit between them.
3. **Red is at most two ahead.** When red has finished slice N+2 and green has not finished N, red
   waits on its own hold (`vigil hold --for log:<slice log>?event=green-done&slice=N`) and reads
   green's slice N before writing N+3, so its tests fit the built system.
4. **Red white-boxes while it waits.** Waiting time goes to white-box tests on green's finished
   slices. Each one is logged (`whitebox-inline` event with slice and test id) and is re-read in the
   dedicated white-box round. White-box work never blocks green: it lands in its own commits and
   never changes a test green is working against.
5. **Both sides are told.** When green finishes a slice the orchestrator tells red (and the
   reviewer, once running); when red finishes one it tells green. Each message goes into the
   existing thread.
6. **The spec gate overlaps green.** A different model gates red slice N while green builds N-1;
   green waits only if the gate is late. Red's brief carries the gate's checklist up front (the
   wrong implementations its tests must reject, positive controls, the look gate for UI) so the
   first gate usually passes (owner, 2026-12-02: "yes").
7. **Reviewers start three behind.** The reviewer starts once green has finished 3 slices and
   reviews in order, three behind green. With fewer than 3 slices, it starts right after red and
   green both finish. When two reviewers are due (a tier-1 round and tier 2, or two families), run
   them on the same commit and do one combined fix round (owner, 2026-12-02: "yes").
8. **Reuse red and green** until the reviewer has finished reviewing all of their work, or until
   the provider's cache TTL lapses or context runs out (table below).

Test this rule must pass (owner-approved, 2026-12-02): on the next sliced feature, the slice logs
show green starting each slice within 5 minutes of red's gate-ok, red never more than 2 slices
ahead, the reviewer starting after green's slice 3, and at least one `whitebox-inline` test logged
while red waited.

4. About five minutes into each slice, the orchestrator reads the log and red's tests and
   pushes on one or two points: direction, a weak input, a missing case. It does not referee
   anything the gate already settled.
5. Each dropped test goes in the log with its reason.

**Each agent holds itself.** Their prompt caches expire at different times, so each waiting agent keeps
its own vigil hold instead of ending its turn. The orchestrator's hold covers all three, so a stalled
agent raises `item overdue`.

**Parallel agents wait warm: the vigil pipeline watchdog (owner, 2026-12-02; vigil 9aca3d9).** Red,
green and reviewers running in parallel never end their turn to wait for each other, and never wait
on an orchestrator relay.
- **Orchestrator, at pipeline start:** vigil `pipeline_create {id, feature, slice_log, roles}`. Roles
  are `red`, `green` and `reviewer:<name>`, each with its `provider` (claude, codex or antigravity)
  and its T3 thread. The defaults are `ahead_max 2`, `green_start_s 300` and `reviewer_lag 3`. Give
  every role brief the pipeline id and its role name. Write `steer` and `pipeline-built` with
  `pipeline_event`, and close with `pipeline_done`.
- **Every role brief says:** "To wait for your next turn, call vigil `wait_turn {pipeline, role}` (CLI
  `vigil wait-turn <pipeline> <role>`) and call it again while `next` says so. Act when it returns
  an event. Log `green-start`, `green-done`, `whitebox-inline` and `review-done` with
  `pipeline_event`. Never end your turn to wait."
- **What vigil does:** each wait returns before that provider's cache lapses. Windows come from vigil's
  cache constants: Claude with its own measured 1 h cache 3000 s, codex 270 s, antigravity 150 s,
  unknown 270 s. A wait returns early when the role's turn event lands in the slice log. Alarms
  arrive on the orchestrator's session hold, once per cause: `green-late`, `red-ahead`,
  `reviewer-late` and `role-cold`. Act on each one. `pipeline_status` shows one row per role.
- **Test (owner, 2026-12-02):** on the next sliced feature, no waiting agent goes cold (each
  transcript shows a wait return at least every provider TTL minus margin). Green starts each slice
  within 5 minutes of red's gate-ok without an orchestrator message. Every window end and alarm is
  in vigil's `pipeline-ledger.jsonl`. Until a feature has passed this test, keep the old fallback
  ready: if `wait_turn` is missing from a role's tools (a thread started before the install), that
  role waits with the blocking vigil `keepalive` instead.

## Why can't this run in parallel? (owner, 2026-11-27)

Ask it at every cut. If the answer is budget, live with the slower serial path. If it is the code (two
slices edit the same file), split the module first or resolve the merge afterwards, whichever is faster.

## Where the rest went (2026-12-02)

- Threads, continue or start fresh: `threads.md`.
- The slice gate, the slice log and vigil hooks, pinned mutants, and the white-box pass with its revert check:
  `slice-gate.md`. Paste its gate and mutant rules into the red and green briefs with the slice rules.

## Batch variant (pilots, and low budget)

Pilots always use the batch flow (`phases.md` §4–§5). Structural work falls back to it on a low budget
(B5), followed by the white-box pass with pinned mutants on the tests it touches.

## Decisions (owner, 2026-11-27)

- Pinned mutants are inline by default; sidecar is the opt-out.
- The orchestrator interjects on every slice in an area whose concern bar is 9; below 9, only when the
  gate fails.
- The orchestrator proposes the slice plan from the bars, the budget and the urgency (vigil advisories,
  agentpace ETAs). A slice's method count follows the trial band above.
- Log events use a vigil `log:` item kind once it ships; marker files until then.
- A review-fix slice takes a soft maximum of three findings; one fix that closes several counts as one,
  and the log names every finding it closes.

Open questions (inline-swap prefix, the vigil `log:` spec) live in the design record.
