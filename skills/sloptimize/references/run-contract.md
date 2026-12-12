# Frozen run contract

Before any baseline measurement, save a versioned contract in project research
with the owner's numbers and source decision. Reuse the journey, measurement
harness and sealed review manifest. Hash the contract; record its hash with
every measurement and verdict. Reject comparisons with missing/different hashes.

## Required per-run choices

Require a primary metric, unit, direction (`lower` or `higher` is better),
workload/scene scope, and explicit target, victory and final bounds. No metric,
unit or performance bound has a universal default. A bound states a finite
number and comparison operator. Use `<`/`<=` for lower, `>`/`>=` for higher.
Validate physical domains for the chosen metric; durations and byte counts
cannot be negative. Never silently assign frame units to another workload.

Target is the ambition to report. Victory is the threshold the exploration must
meet to establish a win. Final is the acceptable selected/distilled outcome.
Missing the ambitious target does not fail an otherwise acceptable result.
Require target at least as ambitious as victory, and victory at least as
ambitious as final, accounting for strict versus inclusive bounds.
All required workloads must satisfy victory for exploration and final for the
selected result, plus positive exploration gain and minimum retention.

## Illustrative contracts

Examples illustrate meanings, not presets or recommendations. Each row uses a
lower-is-better metric; the actual run must supply its own workload and bounds.
Only the first row carries the historical rendering figures.

| Metric and workload | Illustrative baseline | Target ambition | Exploration victory | Selected/distilled final |
|---|---|---|---|---|
| Frame p95, each named rendering scene | measured per scene | <=2 ms | <=4 ms | <6 ms |
| Wall time, one fixed CLI workload | 120 s | <=30 s | <=45 s | <=60 s |
| Startup latency, defined cold-start workload | 1400 ms | <=500 ms | <=650 ms | <=800 ms |
| Peak RSS, fixed memory workload | 1000 MiB | <=250 MiB | <=400 MiB | <=500 MiB |

For the CLI example, exploration at 40 s and final at 60 s meet victory/final
and retain `(120-60)/(120-40) = 75%`. Target 30 s remains unmet. Acceptance still
requires the applicable change-size, semantic and correctness checks.

## Configurable generic settings

| Numeric field | Default | Validation and interpretation |
|---|---|---|
| minimum_runs | 5 | Positive integer, excluding warm-up; separately for every baseline/candidate workload. |
| changed_line_cap_percent | 30 | Finite, 0 through 100 inclusive; final/exploration changed-line ratio is at most this percentage unless waived below. |
| retained_improvement_min_percent | 60 | Finite, 0 through 100 inclusive; retention is at least this percentage for every workload. |
| net_growth_waiver_below_percent | 5 | Finite, nonnegative; strictly lower net growth waives only the changed-line cap. |

Resolve omitted generic settings to these defaults. Require all per-run metric
choices explicitly. Reject NaN, infinity, missing/incompatible units, unsupported
operators, fractional run counts and booleans used as numbers. State reliability
costs of a reduced run count before freezing it. Validate the complete contract
before measurements begin, not after a candidate misses a threshold.

Freeze baseline SHA; workloads and meaningful states; device/host; build mode;
harness revision/command; warm-up and aggregation; relevant seeds, inputs, camera,
resolution and timestamps; thermal/drift policy; correctness checks; applicable
fidelity tolerances; diff options and affected module/directory paths. Include
all implementation changes and assets. Agree on binary size accounting before
measurement when line counts are unsuitable. An empty exploration diff leaves
the final/exploration changed-line ratio unknown, not a division by zero.

## Retained improvement

Let B, N and S be baseline, exploration and selected aggregates in the frozen
metric/unit, separately for each workload. Lower is better: exploration gain is
`B-N`, selected gain is `B-S`. Higher is better: gains are `N-B` and `S-B`.
Retention is selected gain divided by exploration gain. For example, throughput
B=100, N=200, S=170 jobs/s retains 70% of the gain. Negative selected gain fails
a nonnegative retention minimum. A zero or negative exploration gain fails;
it provides no positive improvement to retain, even if an absolute bound passes.
Save every run and report target/victory/final and retention separately.

Once measurements begin, never edit the contract to rescue a candidate. A
changed metric, number, scope or measurement configuration creates a new
revision/hash and requires fresh baseline and candidate measurements. Preserve
the old contract and results in the journey.

## Growth waiver

Before exploration, freeze affected module/directory paths, file-selection and
text-line-count rules, and baseline text-line total L in those paths. Count final
text lines F using identical rules and paths, including new files. Net growth
is `100 * (F-L) / L`. Deletions contribute negative growth. Do not expand scope,
add filler or use unrelated deletions to earn a waiver. Changed-line accounting
and total scoped lines measure different things.

With default threshold 5%, L=1000 and F=1049 waives the configured changed-line
cap; F=1050 or 1051 retains it. A zero, missing or unmeasurable baseline grants
no waiver: record unknown and apply the configured cap. Unresolved binary/asset
accounting grants no waiver; agree on its treatment before measurement.

Below the threshold, explicitly assess legibility and flexibility needed for
supported behavior, citing code evidence. This replaces only the changed-line
cap. Victory/final bounds, retained improvement, correctness and applicable
fidelity approvals still apply. A visual regression fails even at zero growth.
The exact exploration SHA can be final with 100% of its changed lines when the
waiver and all remaining checks pass. No rewrite is required. Approvals bind
that exact commit, contract and artifacts; they do not transfer to changed code.
