# build-loop reference: structure

Read in full before a STEP-BACK reply, a structural-stage review, or a structure score. The
structure concern is scored at every STEP-BACK and in every structural-stage round
(`SCORE[structure]: n/10`, bar equal to legibility's in `bars.md`; `review-ledger brief` asks for it).
Test: a STEP-BACK or structural-stage reply without `SCORE[structure]` is sent back.

## The owner's three questions (2026-12-17)

> "how many methods or parameters must be known in the p80 of all caller cases? Do I need to repeat
> a chain of calls often? What's the source of this boilerplate? Is it from the framework or is it
> from our code?"

1. **Caller knowledge.** At the 80th percentile of callers, how many methods, parameters and hooks
   must a caller know? Fewer is deeper.
2. **Repeated chains.** Does the same sequence of calls into our code recur across callers? A chain
   that every caller repeats belongs in one owner.
3. **Boilerplate source.** Boilerplate the framework demands is a cost of the platform; boilerplate
   our own code demands is a structure finding.

## A Philosophy of Software Design (Ousterhout)

- Deep modules: a small interface over a lot of behaviour.
- Information hiding: a decision lives in one module; leakage spreads it.
- Pull complexity down: the module absorbs it so callers do not.
- Define errors out of existence where the semantics allow.
- A different layer has a different abstraction; pass-through layers add nothing.
- Comments say what the code cannot (see `comment-density`).
- Strategic over tactical: invest in the design, not the next patch.

## Residuality

Walk stressors one at a time and ask which parts survive each. Prefer the structure whose residues
survive the most stressors. Label each stressor inside or residual (`docs/lexicon.md`, "Ergodic
boundary").

## Flyxion: difficulty at the interface

Flyxion, ["Noun-Free Cognition: Difficulty, Abstraction, and the Mobility of Computation"](https://standardgalactic.github.io/research-projects/Noun-Free%20Cognition.pdf):
difficulty is a relation between the task, the abstractions at hand and the constraints, not a
property of the task. An abstraction compiles its dependencies inward and holds only while its
assumptions do; when it fails or leaks, its insides come back into view. Ask:

- How much translation happens between two abstractions here?
- When this abstraction leaks or fails, is the workaround trivial, or convoluted or impossible?
  A workaround that is not trivial is a structure finding.

## Scoring

- 9-10: callers know little, nothing repeats, boilerplate is the framework's, leaks have trivial
  workarounds.
- 7-8: one of these is weak in a place that is cheap to change.
- 6 or below: a shared mechanism that every caller re-implements, or a leak with no simple way out.

## Evidence: `scripts/structure-scan`

```sh
python3 -I skills/build-loop/scripts/structure-scan --base origin/main      # touched classes
python3 -I skills/build-loop/scripts/structure-scan lib/a.dart lib/b.dart --api lib/shared.dart
```

It prints, per class: caller knowledge p80 (outside calls into our code, their named arguments and
overridden hooks; `--api` limits it to one abstraction's names), call chains of 3 that recur in 3 or
more classes, and fields that 3 or more classes each re-declare. It flags p80 over 5. The thresholds
are this check's own starting values; tune them with evidence. The reviewer scores; the scan supplies
the numbers.

## Fixture (owner, SB 6)

> "we had a bunch of handlers that were shared and the interface for using them was convoluted and
> required specific handling and reimplementation across every screen, rather than being a base
> class that is simply interfaced with."

- Early draft: edge `d3c53c24c49416a99bebddf6bda2f27e50badc39` ("Make loading placeholders
  structural across the app"). Each screen hand-wires `PendingContent(pending: _loading && _d == null, ...)`
  around its own flags: `home_screen.dart:3019`, `sleep_detail.dart:515` (plus its own `_mask`),
  `health_screen.dart:711`, `day_timeline.dart:1571` (plus `_pendingReads`), `metric_detail.dart:1145`
  (its own cache key).
- Adopted: stack4, `l1 a765cc11b` through `l8 c0e91c595` (`Shown`, `DetailLoad`).
- Synthetic copy: `scripts/tests/fixtures/structure/` (`handlers/` flagged on all three questions,
  `base/` passes), pinned by `test_structure_scan.py`.
- Measured on the real screens, 2026-12-17: the draft repeats `text -> PendingContent -> PendingRows`
  in 5 classes; stack4 has no repeated loading-display chain, but repeats
  `failed -> load -> detailBody` in 7 detail screens, each building its own failure card with a retry.
  Caller knowledge p80 of the loading API is 5 in the draft (`async_section.dart`,
  `inline_loading.dart`) and 10 in stack4 (`shown.dart`, `detail_load.dart`).
