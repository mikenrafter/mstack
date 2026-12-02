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

This fits the current cap: whichever side Sonnet holds is the one working Claude agent, and Sol
does not count.

## The slice loop

A slice is 2 to 4 tests, plus the pinned mutants they must kill (below), for one small piece of
behaviour. Confirm each slice's scope with the owner before red starts. Scope added mid-slice
joins the running red and green agents' queues; with none running, it goes into
the next slice's red (owner, 2026-11-28).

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

## Threads: continue or start fresh (owner, 2026-12-01)

The aim is an implementation flow that makes sense. It is not about saving every token, and it must
not spend extra tokens just because the work is sliced.

**The red↔green slice loop continues its threads.** Red and green run in parallel and hand work back
and forth on every slice, so each one keeps a single thread for the feature: every red slice and its
holdouts in one, every green slice in the other. The orchestrator's steers, the slice handoffs and
the gate fixes arrive in those threads as new messages (`t3_thread_send`), not as new delegates. The
slice log still records each event, so a replacement thread can pick up from it.

**Everything after a review round starts fresh.** Fix rounds after a reviewer get new delegates
briefed from the ledger, the slice logs and the findings. So do the white-box pass and later stack
slices that come after review.

**Reviewers: by provider.** A review round's argument exchange continues the reviewer's thread only
while the reply lands inside the provider's cache window. Otherwise send a fresh delegate with the
prior review and objections pasted in.

| Provider (models) | Cache window | Long-context follow-ups | Slice loop | Reviewer argument within a round | Next review round |
|---|---|---|---|---|---|
| `claudeAgent` (Sonnet, Opus, Fable) | about 1 h | holds up well | continue | continue | continue the same reviewer if under an hour has passed and its context is under ~150k, otherwise fresh |
| `codex` (Sol) | about 5 min (owner, 2026-12-01; not yet measured here) | no quirk logged; it does keep running after a verdict (`quirks.md`) | continue (the decisions held in the thread outweigh a cache re-read) | continue if the reply lands within ~4 min, otherwise fresh | fresh |
| `antigravity` (Neon) | about 3-5 min (measured, `quirks.md`) | needs fresh starts past ~100k | continue only below ~100k context; at that point hand over to a fresh thread briefed from the slice log | continue if the reply lands within ~3 min, otherwise fresh | fresh |

When a continued thread passes its model's context cap, start a fresh one and brief it from files.
Never keep a thread just to save the brief.

## Why can't this run in parallel? (owner, 2026-11-27)

Ask it at every cut. If the answer is budget, live with the slower serial path. If it is the code (two
slices edit the same file), split the module first or resolve the merge afterwards, whichever is faster.

## The slice gate (red runs it; a program decides)

`tq slice check N` passes when:
- `tq lint --since <slice base>` shows no gating rows on the slice's tests;
- every new test fails on an assertion, never on an import, compile or collection error. The
  check runs in a scratch copy at red's commit, not in green's live tree;
- each test has `# catches:` naming a pinned mutant id, and a *when X, then Y* test has a
  `# reaches:` note in one of the two forms in `phases.md` §4 (another test's name, or the
  condition and effect in your own words);
- every pinned mutant in the slice is killed by the test that names it. This is checked once
  green's code lands, because a mutant needs code to mutate.

Red sees the gate output directly. The orchestrator steps in only on a failure red cannot
settle, or for the five-minute check.

Read [holdouts.md](holdouts.md) before the red and green briefs.

## The slice log, and vigil hooks

One append-only log per slice, `slices/<feature>/NN.jsonl`, with these events:
`proposed`, `gate`, `argument`, `dropped`, `green-note`, `slice-done`, `white-box`, `mutant`.
A readable `NN.md` is generated from it.

- Green reads the log when it picks up a slice and adds `green-note` events. That gives it the
  debate without stopping it and without making it hold every message in context.
- **vigil hooks (owner, 2026-11-27).** Each agent holds on the log events it waits for, through a
  dedicated vigil `log:` item kind: red on `green-done`, green on `gate-ok`, and the
  orchestrator on `dropped`, `argument` and gate failures. No marker file per event. Until
  `log:` ships, marker files stand in.
- The logs are the retro's raw data: which reasoning keeps producing tests that get dropped,
  which slices argued longest, and which mutants survived.

## Pinned mutants

Each test names the wrong implementation it catches, as a mutant with an id that a program
can apply. Then mutation testing is a check tq runs, not something we ask an agent to do.

Two formats: inline (default, below) and a sidecar file (`.tq/mutants/M-012.json`, opt-out).

**Variant B: inline (owner, 2026-11-27).** The swap sits as a comment block right above the
lines it replaces. There's no sidecar and no anchor to match. A reader, a reviewer and the
agent editing that code all see the assumption and its wrong version in the same place.

```python
def window(items, n):
    # tq-mutant M-012 boundary assumes=A-07 killed-by=test_last_item_kept
    # | return items[:n - 1]
    return items[:n]
```

```rust
// tq-mutant M-031 drop-effect assumes=A-02 killed-by=store::tests::flush_writes_once
// | // self.flush()?;
self.flush()?;
```

- The header line gives the id, the flip type, the assumption and the killing tests.
- Each `| ` line is one line of the swap. By default the swap replaces the same number of code
  lines right below the block. `replaces=N` overrides that count.
- tq applies the swap in a scratch copy only, keeping the indentation of the lines it replaces.

tq applies a swap only in a scratch copy, and flags a mutant `stale` when a later commit edits the lines
below a block but not the block.

**Which flips.** Each mutant challenges one assumption. The guideline set, in order of how
often it found real bugs in the corpus rounds:

| Flip | Example |
|---|---|
| boundary | `<` ↔ `<=`, `n` ↔ `n-1`, inclusive ↔ exclusive end |
| skip the branch | drop an early return, a guard or an error path |
| constant result | return the empty value, the default or the input unchanged |
| drop an effect | skip a write, a lock, an invalidation or a notify |
| order | reverse an iteration, swap two arguments, reorder two state steps |
| wrong fallback | take the fallback on success, or never take it |
| swallow | catch and continue where the code must fail |

A random mutant does not count. Each one names its assumption (`assumes:`), and each assumption
gets at least one mutant.

**What tq checks** (`tq mutants check`), each mutant in its own scratch copy:

| Outcome | Means | Action |
|---|---|---|
| killed by its named test | the test holds | none |
| survived | the test is weak, or the assumption was false | red fixes the test, or the assumption ledger records that the assumption did not hold |
| anchor missing | the code was restructured | retire the mutant; the journey says why |
| no longer expressible (e.g. a type now rules the bug out) | the structure guarantees it | the test may be redundant; the journey records the guarantee the structure now gives, so later agents know why the architecture moved |

Mutant ids point at the assumption ledger (`assumes=A-nn`).

## White-box pass and the revert check

When green is mostly done, red reads the whole implementation, adjusts tests at the real edges
and adds mutants for parts that are not obviously correct. For each adjusted test,
`tq revert-check TEST --mutant ID|--revert COMMIT` must show it red with the code broken and
green with the code back.

**Data safety 10.** It works only in a scratch worktree (`git worktree add --detach`), never runs
`stash`, `reset`, `checkout` or `clean` in the live tree, checks the live tree's status and file hashes are
unchanged before and after, and writes a `kill` event to the test ledger per result.

## Batch variant (pilots, and low budget)

Pilots always use the batch flow (`phases.md` §4–§5). Structural work falls back to it on a low budget
(B5), followed by the white-box pass with pinned mutants on the tests it touches.

## Decisions (owner, 2026-11-27)

- Pinned mutants are inline by default; sidecar is the opt-out.
- The orchestrator interjects on every slice in an area whose concern bar is 9; below 9, only when the
  gate fails.
- The orchestrator proposes the slice plan from the bars, the budget and the urgency (vigil advisories,
  agentpace ETAs). A slice covers at least two methods and at most one module.
- Log events use a vigil `log:` item kind once it ships; marker files until then.
- A review-fix slice takes a soft maximum of three findings; one fix that closes several counts as one,
  and the log names every finding it closes.

Open questions (inline-swap prefix, the vigil `log:` spec) live in the design record.
