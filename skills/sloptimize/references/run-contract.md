# Frozen run contract

Before any baseline measurement, save a versioned contract in the project's
research directory with the owner numbers and source decision. Reuse the
journey file, measurement harness and fidelity manifest. Hash the contract;
record its hash with every measurement and in the sealed review manifest.
Reject comparisons with missing or different contract hashes.

| Numeric field | Default | Validation and interpretation |
|---|---|---|
| frame_p95_target_ms | 2 | Finite, positive; target is met at or below this value in every scene. |
| victory_p95_ms | 4 | Finite, positive; victory is at or below this value in every scene. |
| final_p95_limit_ms | 6 | Finite, positive; accepted final is strictly below this value in every scene. |
| minimum_runs | 5 | Positive integer, excluding warm-up; applies separately to every baseline/candidate scene. |
| changed_line_cap_percent | 30 | Finite, from 0 through 100 inclusive; final/exploration changed-line ratio is at most this percentage. |
| retained_speedup_min_percent | 60 | Finite, from 0 through 100 inclusive; retention is at least this percentage in each scene. |

Expose all six fields as run settings. Resolve omitted values to defaults and
validate the complete record before measurement. Reject NaN, infinity, invalid
units, fractional run counts and booleans used as numbers. Require
`target <= victory < final limit`; save units explicitly. State reliability
costs of a reduced run count before freezing it. These defaults are workflow
choices, not hardware-independent performance guarantees.

Freeze baseline SHA; scenes and meaningful states; device/host; build mode;
harness revision and command; warm-up and aggregation; seeds, inputs, camera,
resolution and animation timestamps; thermal/drift policy; correctness checks;
fidelity tolerances; diff options and affected module/directory paths. Include
all implementation changes and assets as required by the skill. A binary size
measure must be agreed before measurement when line accounting is unsuitable.
An empty exploration diff has no defined final/exploration line ratio; report
that check unknown instead of dividing by zero.

For baseline B, exploration N and final S, per-scene retention is
`(B-S)/(B-N)` on the median p95 values. `B <= N` fails the positive-speedup check.
Store all runs, not just medians. Report target, victory, strict final limit,
changed-line cap, retention, correctness and fidelity outcomes separately.
An accepted exploration SHA may also be the final SHA only if every check
passes under the frozen settings. Record that identity instead of a cosmetic
rewrite. Reuse fidelity approval only for the same exact sealed artifacts.

Once measurements begin, never edit the contract to rescue a candidate. A
changed number, scope or measurement configuration creates a new contract
revision/hash and requires fresh baseline and candidate measurements. Preserve
the old contract and results in the journey.
