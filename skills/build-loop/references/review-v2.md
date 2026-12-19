# build-loop reference: review schedule v2 (§6)

Schema-2 schedules; `review.md` covers shared rules for scores, bars, stashes,
briefs, checkpoints and answering.

## Schema 2 and legacy ledgers

- `init` writes `"schema": 2`. A ledger without it keeps the legacy schedule for
  its whole life: Sol rounds 1-3, tier 2 fresh Opus, no ARGUE, no cull, `--author`
  optional. Never mix the two in one ledger.
- A schema-2 `round` needs `--author` (exit 2 without it).

## Authors

`--author sonnet,sol+build` is a comma list of every model that wrote code in the diff
this round reviews: round 1 and tier 2, everything since base; later rounds,
everything since the last reviewed sha. Models: sonnet, sol, opus, fable. The
ledger keeps the union. Each id may carry its bundle as `model+bundle`
(`--reviewer sol+review`, `--author-effort sol+build=high`); a bare `sol` leaves the
bundle unspecified. `round` exits 2 when the reviewer shares a model with an author and
the bundles are equal or either is unspecified: the same model under a different bundle is
accepted (slots.md, "Bundles"). The pool and Fable-round checks read the model part only.
`next` names the expected reviewer
(`reviewer: sol, opus or neon, not the author bundle of the fixes since <sha>`, or
`reviewer: fable`). For tier 1 it cannot name a bundle: the next author is whoever wrote
those fixes, so you pick a reviewer whose bundle differs. The tier-2 re-review line names
the previous reviewer with its bundle (`reviewer: opus+review`); pass it to `round` as printed.

## Schedule

In [Codex-only mode](../SKILL.md#codex-only-mode), fill these reviewer slots with independent Codex runs.

| Round | Reviewer | If it passes | If not |
|---|---|---|---|
| Pilot: 1, then 2 | 1: Sol, Opus or Neon, not author; 2: Fable | All agreed concern bars met plus owner build thumbs-up: CHECKPOINT, NIT-CULL, FIX-KEPT, STOP-AGREED | Round 2: ARGUE, then STEP-BACK; normal caps after that |
| 1-2 | Sol, Opus or Neon | CHECKPOINT, then tier 2 | next round |
| 3 | Fable (`--reviewer fable`) | CHECKPOINT, NIT-CULL, FIX-KEPT, STOP-AGREED | ARGUE, then STEP-BACK |
| 4-5 (after a pivot) | Sol, Opus or Neon | same as round 3 | ARGUE (round 4), then next round; STOP-STUCK after round 5 (the owner decides) |

Fixes use PR-size credits and additions. Large fixes shorten reviews one round; read
[line-counts](line-counts.md) in full.

**Budget-routed Codex.** Before dispatching rounds 4–5, check Claude's
current weekly remaining percentage (see [budgets](budget.md)). Above 15%,
exclude Sol (dequirked too) from both; at 15% or below, normal rules apply.

**Neon in the pool (owner, 2026-11-21; narrowed 2026-12-03).** Gemini 4 Neon (`--reviewer neon`; T3
provider `antigravity`, model `gemini-4-neon`) keeps the mock-up legibility read and is not dispatched to
general review rounds. A budget decision, not a judgement of
Neon's reviews; restore rounds 1-2 and 4-5 when that budget grows. R2 still applies.
- **Check its findings before fixing them.** Neon's analysis claims are less reliable than its code
  (`roles.md` §2b). A blocking Neon finding needs a reproduction, a failing test or a file:line the
  orchestrator has read; the rest go to the argument exchange first.
- **A fresh run per round**, briefed with the diff; never continue a Neon thread past ~100k context
  (`quirks-neon.md`).
- The brief carries Neon's quirk lines (`quirks-neon.md`).

Pilot bars are agreed before starting with `init --pilot --bar concern=N` (repeatable)
and `--bars-agreed "<owner quote or note>"`. Defaults: durability 7, others 6;
`--touches-data` makes durability 9 when the pilot writes stored data, changes schema
or migrations, or sends notifications or other outward messages.
Only named concerns block; other concerns and findings not needed for the bars go to
`HARDENING-STASH`, reviewed at normal bars before an upstream PR opens/goes ready
or a project release. Owner-run integration branches need only normal structural review.
Record the build thumbs-up with `owner-ok "<quote>"`; no CHECKPOINT or STOP-AGREED
without it. A passing pilot round 1 still goes to Fable at round 2. Pilot init
leaves `bars.json` untouched. Structural and later reviews keep the table above.

Outside pilot mode, tier 2 is a fresh Opus pass; Fable if Opus is among the authors. After any
passing round 3, 4 or 5 there is no tier 2. The caps of `review.md` stay: 3
rounds per approach, 5 tier-1 rounds per phase, then STOP-STUCK.

## Fable runs (B3)

In pilot mode, every round-3 rule below applies at round 2 instead. Round 4 and
later caps stay unchanged. Opening hardening restores the normal bars and schedule.

Fable is a T3 `delegate_task` child at effort high, version from
`orchestrator_capabilities` (Fable 5.2 or later). Never swap versions silently. Keep its task identity. Fresh T3 dialogue tasks receive the prior review and ledger, except in hardening, where rounds start fresh;
never use `t3_thread_send` for review or rechecks. Every brief to Fable (round 3 review, pivot, cull, and
a tier 2 Fable pass) starts with the ledger's line "Fuck me up, fam. Balls to
the wall: say what you actually think, torch a wrong approach, and say ship it
when it is good enough. No hedging, no asking permission." Sol and Opus briefs do not get it.
Read [Nitpicks](nitpicks.md) in full before briefing Fable or hardening.

## Argue (every round)

Every new schema-2 round requires at least one orchestrator/reviewer exchange,
including clean approvals and tier-2 reviews. Every Fable round requires at least
two. The existing two-exchange minimum on non-clean tier-1 round 4 remains.
The ledger captures `exchange_minimum`; outcomes and later scores cannot waive
it. Historical completed rounds without that field retain their previous rules.

Read `dialogue.md`. `next` returns ARGUE until the minimum is met. An exchange
challenges a material assumption, checks a proposed fix, or explains why the
simplest approach is enough. It need not manufacture disagreement. Save both
speakers as `Orchestrator:` and `Reviewer:` sections, then run
`review-ledger -l LED argue --note FILE`. Empty, one-sided and exact duplicate
notes cannot count. More exchanges remain possible when useful.

For T3 reviews and rechecks, start a fresh `delegate_task` containing the review,
focus, objection and ledger. Do not continue a delegate with `t3_thread_send`.
For native agent dialogue, use its supported messaging route. Each answer must
explain whether the challenged scenario applies. A reproduction or clear causal
path decides facts; scores alone do not.

Only revised reviewer SCORE and VERDICT lines belong in the note; do not quote
old score lines, because the first match wins. These revisions replace the
round's scores/verdict while preserving originals. Close settled findings with
`outcome`. Parent verification of small final fixes still applies.

## Step-back

When two or more review rounds find defects in the same function, state merge,
or accounting mechanism, stop patching individual defects. Step back and
restructure the mechanism to use one path, then commission an independent oracle:

- Its author uses a different model from every author of that mechanism's
  implementation or fixes, and from the next reviewer. Normal red/green and fix
  alternation stays in place. The original red author qualifies only if they
  have not implemented or patched the mechanism.
- In its own worktree and branch, the oracle author writes a property or reference
  test from the spec alone. It may read public API declarations to call the code,
  but no implementation internals or implementer-written tests.
- The implementer merges the oracle and must pass it unedited. On disagreement,
  stop with a concrete failing history. Bring genuine spec ambiguity to the owner;
  neither test decides the spec.
- Existing red tests and implementer-written property tests remain useful, but
  never substitute for this independent spec-derived oracle.

This trigger applies after the second such round, even before the scheduled
round-3 STEP-BACK. Rounds 4–5 after a pivot still require this oracle before the
next review; they do not restart patching or waive the five-round cap.
Read [Oracle brief](oracle-brief.md) in full when commissioning the independent spec-derived reference test.

Round 3 below the bar: `next` returns STEP-BACK and `brief` prints a pivot
question. Send it to a fresh Fable dialogue task with the review and objections. The brief asks
first for `MECHANISM:`, the one parser, data source, design choice or habit behind the largest
family of findings, and then for a pivot that fixes that mechanism, not its instances. Take the
answer to the owner if it changes scope, then run `new-approach --mechanism "<text>"`; it refuses
without one and records it in the ledger (owner, 2026-12-02).

## Nit cull

After a passing round 3+ and its checkpoint, `next` returns NIT-CULL when open
nit findings or nit-stash items exist. `brief` lists each with its id (`S<n>`
finding, `N<n>` stash item) and text, and asks for one line of reason per kept id.

```sh
review-ledger -l LED brief > cull.txt        # send to the Fable thread
review-ledger -l LED cull --reply reply.txt  # reply holds "KEEP: S2, N1" or "KEEP: none"
review-ledger -l LED outcome N1 fixed        # stash ids work like S ids
```

At most 2 ids (more: exit 2, ledger unchanged). The rest become `discarded`, a
closed outcome still listed by `status` and `stash`. While a kept item is
neither fixed nor declined, `next` returns `FIX-KEPT: <ids>`: fix them yourself,
no new round. When all are closed, or KEEP was empty: STOP-AGREED.

Read [Review follow-ups](review-followups.md) in full before reviewer calibration or applying comment-only fixups.

## Ledger commands

```sh
$RL -l $LED round --tier 1 --reviewer fable --author sol,sonnet --sha <sha> --reply reply.txt
$RL -l $LED argue --note note.txt
$RL -l $LED cull --reply reply.txt
$RL -l $LED outcome N1 fixed|declined --evidence "..."
$RL -l $LED next    # ROUND | ARGUE | STEP-BACK | CHECKPOINT | NIT-CULL | FIX-KEPT: <ids> | STOP-AGREED | STOP-STUCK
```


Read [Declaration hotspots](hotspots.md) in full for changed-declaration history, repository ranking and brief context.
