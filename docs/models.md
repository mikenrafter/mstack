# Models: budgets, cache windows and context

The limits behind the rules in [A8 and A9](../README.md#a8) of the build loop. A session that waits past its cache window pays to re-read everything, so vigil's wake-up times sit just inside each one. Figures are from my own accounts and measurements, as of 2026-12-02.

| Model | Budget windows | Cache window | Context | Slots and roles |
|---|---|---|---|---|
| Sonnet · Opus 5.5 · Opus 5.6 · Fable (Claude) | 5-hour and weekly windows. Under 15% left: 5-hour, wait or shift to Sol; weekly, switch Claude roles for the week | about 1 h; vigil wakes the orchestrator at 3000 s | continue a reviewer under ~150k and under an hour, else fresh | up to 6 agents in all; lowering the cap never cancels running work. Sonnet runs through Antigravity first (its own Claude pool); Opus and Fable stay on the Claude plan |
| Sol (Codex) | weekly only, no 5-hour limit; under 15%, switch Sol's roles for the week | about 5 min (not yet measured); vigil 270 s | continue the slice-loop thread; fresh for each review round | runs in parallel; red, holdouts, spec gate and every review seat except Fable's and hardening's last Opus, each as a bundle with its interventions; heavy builds on Boat |
| Neon (Gemini 4 Neon, Antigravity) | 5-hour and weekly, switch at 20% left; the Pro plan carries about one busy Neon thread | 4 to 5 min (measured); vigil 150 s | fresh past ~100k; no idle wait over ~4 min inside a run | mock-up legibility reads only, a budget choice; general review rounds return when its pool grows |

The [efficiency radars](../README.md#a8) use [Slopalytics](https://slopalytics.com/) cost per task, tokens per task and output speed from the 2026-12-16 snapshot. Missing effort metrics retain the previous figures, marked in the README source table.

## Model eligibility and bundles

Sol's minimum is GPT-6.1; GPT-6.2 Sol is blacklisted at every effort and in
every bundle. Use GPT-6.1 Sol for current assignments. Other families keep
their existing role-specific floors and exclusions.

Resolve the exact provider, family and version before choosing a bundle;
a blacklist overrides any minimum or role assignment.

Read the [selection policy](../skills/build-loop/references/model-policy.md)
for blacklist precedence, version checks, trials and bundle provenance.

## Radar ratings

Opus 5.5 (`claude-opus-5-5`) is the orchestrator. Its existing six scores and
Slopalytics inputs are unchanged; the snapshot already identifies that version.
Opus 5.6 (`claude-opus-5-6`) is the more capable, quirkier delegator and
implementer. The one-point changes below are proposals for confirmation.
Astra (`gpt-6.3-astra`, high effort) takes the midpoint of Sol 6.1 and
Opus 5.5 on each score axis, before interventions. No Astra intervention
has been assumed.

| Score axis, out of 10 | Sol 6.1, before interventions | Opus 5.5 | Astra midpoint | Opus 5.6 proposal |
|---|---:|---:|---:|---:|
| Copy | 4 | 8 | 6 | 7 (−1) |
| Juggling | 6 | 8 | 7 | 7 (−1) |
| Talking with me | 4 | 8 | 6 | 7 (−1) |
| Ceiling | 9 | 9 | 9 | 10 (+1) |
| Mild mistakes | 6 | 8 | 7 | 9 (+1) |
| Few false refusals | 6 | 4 | 5 | 5 (+1) |

The existing scores date to 2026-12-04. The new midpoints and proposed deltas
follow the owner's 2026-12-28 direction. All midpoints are whole numbers.
The 2026-12-16 Slopalytics snapshot has no Astra or Opus 5.6 rows, so their
Cheap, Fast and Few tokens axes are missing. They inherit no efficiency figure
from another version.

The new pairs are Opus 5.5/Opus 5.6 for delegation and building, and Astra/Sol
for Codex reviewing and building. Existing comparisons remain. Each pair uses
its established family colour, with circle and square markers distinguishing
models. Reference role floors do not assign new roles; the assignments in
A8.a and A8.b still apply.
