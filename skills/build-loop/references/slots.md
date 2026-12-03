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
