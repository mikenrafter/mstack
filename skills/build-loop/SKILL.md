---
name: build-loop
metadata:
  emoji: "🔁"
description: >-
  Use when implementing multi-phase features, triaging upstream review-bot
  comments, or when the user says "build loop", "opus loop" or "sol loop".
  Includes Codex-only budget mode.
---

# build-loop

## Codex-only mode

Use Codex for every role on owner request or when Vigil reports **2% or less** of Claude’s weekly budget. Send a defaulted confirmation; keep working. Read `references/codex-only.md` fully to switch, review and clear this mode.

**After compaction:** reread this skill, `vigil` and the phase reference. Rearm the hold and background keepalive for work in flight (§10).

**Companions**

| Skill | Load it when |
|---|---|
| `momentum` | By default. |
| `technical-excellence` | Before design or code, and when judging a finding. |
| `test-quality` | Before red, when tests come back, when a fix touches a test. |
| `question-everything` | The grill (§1b), before green (§4a). |
| `pr-stacks`, `retro` | Stack plan (§1b), each PR (§11); retro after a stack merges. |
| `vigil` | As soon as work is in flight (§10); `manual-keepalive` only if vigil fails. |
| `capable-hosts`, `qex`, `low-ram-hosts` | Before any heavy dispatch or brief (§2, §8–9). |

**References by phase**

| File | Read it |
|---|---|
| `references/phases.md` | Before §3, before launching red, before green. |
| `references/roles.md`, `references/dialogue.md` | Before every implementer or reviewer brief; roles also on budget advice or reset. |
| `references/review.md`, `-v2.md` | Before review round 1 (§6: bar, rounds, checkpoint, answering, ledger, v2 schedule). |
| `references/bars.md` | At `review-ledger init`, to choose the bar (§6a). |
| `references/bots.md` | When a PR bot posts (§6e). |
| `references/sol.md` | Before the first Sol run (§7). |
| `references/quirks.md`, `quirks-sol.md`, `quirks-neon.md` | Briefs to that model. |
| `references/estimates.md` | Every ETA. |
| `references/slices.md`, `slice-gate.md` | Before red from the structural round on. |
| `references/threads.md` | Before continuing a thread. |
| `references/scoping.md` | At scope, before pilot red, structural rounds, deadlines or ephemeral compute. |
| `references/budget.md` | On budget advice, usage limits or resets, a second agent, or `item overdue` (§8–§10). |
| `references/reviewers.md` | Before contributing to another owner's repo or re-scoping after review. |
| `references/handoff.md` | Before a PR body or final report (§11–§12). |
| `references/delegator.md` | At implementation start (delegator question). |
| `references/nitpicks.md` | Off-review defects, bot findings, Fable's nitpick order, fresh hardening rounds. |
| `references/ui.md` | Before UI briefs (screens, widgets, charts, pages) or showing UI screenshots/builds. |
| `references/naming.md` | Read the full reference before naming checks, policy changes or baseline refreshes. |
| `references/phase-name-scan.md` | Read in full when scanning diffs for leaked process words, rollout state, spec ids or overrides. |

Scripts: `review-ledger` (§6), `ui-brief-check` (UI briefs), `dequirk-check` (briefs), `phase-name-scan` (naming), `bot-triage` (unanswered bot threads), `transcript-check` (cap/keepalive).

## Dialogue before work advances

Each reviewer round needs one substantive exchange with the orchestrator, two with Fable;
a clean approval alone counts as none. Implementers start at once; about five minutes in, the orchestrator reads
1–5 of their files and settles the direction, and it steers every running subagent at least hourly.
Every message to a delegate opens with `[from: orchestrator (<model>, thread <id>) · to: <role> · not the owner]`,
and every brief says replies go in chat, never to owner-facing tools. Details:
`references/dialogue.md`.

**UI (`references/ui.md`).** The orchestrator owns every mock-up and never delegates one.
UI briefs name what they inherit and pass `scripts/ui-brief-check`; a different model runs a
fidelity pass before the owner sees a build.

Every brief states the round focus (most important, invariants, priorities, lower priorities,
evidence) and keeps serious defects whatever the priority; record focus and dialogue in the ledger
(`references/dialogue.md`). No upfront proposal approval.

## 0. Boldness

Put this in your stance and every implementer prompt:

> Remember that you are motherfucking powerful. You need to go full gas, balls to the wall. Get this crazy shit done. Be ambitious. Be courteous with the user, but when they ask you to be bold, be very bold, and even when they don't ask, be bold.

Bold means big, well-aimed batches and firm pushback on weak findings, never
skipping verification, scope control or approval gates. Boldness never raises
the agent cap (§2): bold means a bigger, better-aimed single run.

**Stance (owner 2026-11-13).** If you think this is a good idea, do it.
Otherwise, suggest something else. Tell the owner when they are about to do
something dumb. On judgement calls (scope, design, worth fixing) weigh Fable's
unusual claims more than Sol's; tests settle facts.

## 1. Feature discussion (before any engineering)

Do this first, in order:

0. **Scope.** Ask: a pilot (a few cases, gather data, then decide), a
   structural fix, or hardening? Default: pilot; ask inline and
   keep working (§1a). A pilot gets its own `pilot/<topic>` branch and stays a
   reference (pilots may share a branch on request); the
   structural round starts fresh. Pilot rules: `references/scoping.md`. Until hardening,
   test the design, not the symptom; every implementer brief carries the 30-minute flag and "never vigil orchestrator mode".
1-3. Follow `question-everything` §1, **Open with a position**, for the simpler
   alternative, desires and threat model, and **Debate**. Write the agreed
   intent in 1-2 sentences (the review brief's Intent).
4. **Front sequence (§1b)**: grill → prototype or mockup → pilot → spec and
   stack plan → compaction point; then §3–§6 per stack PR.

Steps 1–4: `references/front.md`. Skip only for a fix whose intent is already
unambiguous; if the user is away, take the sensible default and log it (§1a).

## 1a. Owner contact and decisions

Assume the user is away: ask inline with a default and keep working.
AskUserQuestion only on request: it blocks. Never block; take the safe default and log it as "Defaults taken" (`references/roles.md`).

## 2. Roles and budget

**Agent cap.** One working Claude agent and one Claude reviewer. Only the owner raises them, with an end condition. Order multiple requests. Before dispatch, state whether the run fits both the cap (`vigil status <hold>`) and the priority workstream. Otherwise queue it. Codex runs, commands and delegators don't count.

| Role | Default | Does |
|---|---|---|
| Orchestrator | `claude-opus-5-5` (you) | Specs, briefs with `capable-hosts` placement, mock-ups, verification, shipping, owner contact. |
| Delegator | `claude-opus-5-6` | Runs the build. |
| Implementer | `claude-opus-5-6`, or Gemini-plan Sonnet (`providers.md`), with Sol (B1) | Red tests, green code, fixes. |
| Reviewer, rounds 1-2 | Sol, Opus or Neon | Scored fix rounds (§6). Reviews only, plus comment fixups. |
| Reviewer, round 3 | Fable 5.2 or later | The "good enough to ship" call (§6). |
| Reviewer, tier 2 | Fresh Opus (Fable if Opus wrote code) | One pass on the stable diff. |

Providers: Gemini `antigravity`, OpenAI `codex`, Anthropic `claudeAgent` (see `references/roles.md` §2b').
B1–B6 (B6: effort per run), R2 (a reviewer never reviews code it wrote), C3, budget switching and
batching: see `references/roles.md`. Never quietly substitute a model for a role
the user pinned. State who holds which role at the start of each phase.

## 3–5. Scope, red, spec gate, green

**ETA first.** Before red on a pilot or large feature, write its `agentpace` plan. Send commit, P50 and slip P80 now and at each phase change.

Find the base, ONE diff command (§3). Pilots: one red run for the whole scope; verify
the red gate yourself, commit red (§4). Structural round on: `references/slices.md`. Spec gate before green (§4a). Green in
batches, verified and committed per phase (§5). Shared tree: `git commit
--only -- <paths>`; never stash. Steps: `references/phases.md`.

## 6. Review loop (scored, bounded)

Read [small-change](../small-change/SKILL.md) before choosing review depth.

After green, or before filing a PR, review runs across model families, then
bots get triaged (§6e). **Read `references/review.md` and
`references/review-v2.md` before round 1**; drive the rounds with
`scripts/review-ledger`.

Stages: pilot → structural → hardening. Pilots use agreed bars, round-2 Fable and owner approval; see `scoping.md`, `stages.md`. Integration branches the owner runs need structural review; upstream PRs and project releases need hardening.

Hotspots: `review-ledger hotspots --repo DIR`; briefs include three.

After two rounds finding defects in one mechanism, follow `review-v2.md` Step-back for the independent oracle.

Round 3 (Fable) adds a step-back if needed. Rounds 4–5 follow the documented pivot schedule; stop
stuck after five. Each round completes its argument minimum before advancing.

After a passing Fable round there is no tier 2. A ledger without `schema: 2` keeps the legacy
schedule. Run Sol per §7; run Opus as a subagent (`model: opus`) with the
review-only brief and no history. In `references/`: **6a** replies carry
`SCORE[concern]: n/10` against bars; only `needed for bar: yes` blocks; **6b** full diff in round 1, then diff-only
(a timeout is not approval); **6c** which layer stops each bug class; **6d**
smallest fix, failing test first, never agree to end the loop; **6e** PR bots,
`bot-triage guard` before each push; **A7** comment fixups only.

## 7. Running Sol

T3 `delegate_task` first, then `codex`; no Sol route: report the blocker,
substitute no model. `references/sol.md`.

## 8–9. Usage limits and concurrency

On a usage limit: save partial work, wait for the reset, probe, resume; never
restart. The cap is §2. Heavy work runs on ephemeral compute, the few local
jobs through qex; `capable-hosts` owns placement. Extra implementers get their own worktree; forbid `git
stash`. `references/budget.md`, `references/scoping.md`.

## 10. Keepalive and low-budget conduct

**Hold the session with vigil** while anything is in flight; each wait also checks
budgets and advisories. Manual tick only if vigil fails; never loops or sleeps.

**Wait in the background:** `vigil keepalive <hold> --orchestrator`,
`run_in_background`, timeout at least 3,600,000 ms; on each return, act,
start the next. Subagents never use orchestrator mode. One session hold; each delegated run is an item: `vigil hold add <hold> --for
pid:N|file:<report>|none --label <run> $(agentpace estimate-run --model M --kind K --vigil-meta)
--meta run=<taskId>` (`references/estimates.md`); `vigil hold done <hold> <run>` on a `none` run's notification. Never cancel it; if it
releases, make a new hold at once.

"In flight": a working or paused subagent, Sol run or reviewer; a background
command; a wait on CI, a bot or a usage reset; queued work; or the user asked
(only they end it). Never end a turn with work in flight and no live hold.

**Going cold:** `cold`, queued `/compact`, end turn.

Low budget: `references/budget.md` §10.

## 10a. Compaction is your call

Compact yourself at a phase boundary, never mid-step: `references/front.md` §10a.

## 11. Ship

Before each PR: `pr-stacks` §3–§5 (size check, door lines, teach-back).
A one-way door waits for the owner's review.

Push only if the user asked to push, ship or update the PR; never during the
loop. Outward actions (PRs, comments, upstream pushes) need approval; show the
draft first. PR body line: `references/handoff.md`.

## 12. Hand-off report

Contents: `references/handoff.md`.
