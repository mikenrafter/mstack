# build-loop reference: unlocking a slot for budget routing

`scripts/slot-brief --slot <slot> --model <model>` prints a model's status, brief lines, orchestrator
checks and pairing conflicts for a slot (data: `slot-matrix.json`).

**Unlocking a slot (owner, 2026-12-03).** The default roles stay (Sol red, Claude green; Fable and
Opus hold the round-3, tier-2 and nitpick-pick seats) until a model's quirks for that slot have proper
interventions. A cell in `slot-matrix.json` becomes fillable by budget when (1) every quirk that blocks
it has an intervention that `scripts/slot-brief` prints (brief lines and orchestrator checks), and
(2) a trial with those interventions meets the cell's pass bar on ledger evidence (rounds to the bar,
findings fixed against disputed, time against P80). Until both hold, the cell stays `not-yet` or
role-rule, whatever the budget. Test: Sol green stays unavailable for budget routing until its
"struggles in implementation" quirk has a slot-brief intervention and a recorded trial passes.

**Review seats under budget (owner, 2026-12-03).** With its interventions, Sol may take any review
seat except Fable's (round 3, step-back, nitpick cull) and the final fresh-Opus tier 2 of a hardening
pass. Test: a structural-phase tier 2 with Claude low goes to Sol with `sol-tier2`; round 3 and the
hardening pass's last tier 2 never do.

**Bundles (owner, 2026-12-03).** A model plus its intervention set is one identity, a bundle (for
example Sol with `sol-build`, or Sol with `sol-verdict` and `sol-oracle`). Wherever two seats must be
held apart (red and green, holdout writer and green, spec gate and spec author, reviewer and author),
the bundles must differ. The models may differ as well; keeping the same model under a different
bundle is allowed when it saves cost, never required. Lean on Sol where budget calls for it. Fable's
seats and the hardening pass's final tier 2 are named seats (Fable; a fresh Opus), not separation
rules. Test: Sonnet red with Sol green is allowed; Sol holdout writer under `sol-build` with Sol green
under `sol-build` plus `sol-impl` is also allowed; the same bundle in both seats is not.
`review-ledger round` enforces it for reviewer and author: write ids as `model+bundle` (`--reviewer sol+review --author sonnet,sol+build`); a bare model leaves the bundle unspecified and is refused against the same model.
