# Models: budgets, cache windows and context

The limits behind the rules in [A8 and A9](../README.md#a8) of the build loop. A session that waits past its cache window pays to re-read everything, so vigil's wake-up times sit just inside each one. Figures are from my own accounts and measurements, as of 2026-12-02.

| Model | Budget windows | Cache window | Context | Slots and roles |
|---|---|---|---|---|
| Sonnet · Opus · Fable (Claude) | 5-hour and weekly windows. Under 15% left: 5-hour, wait or shift to Sol; weekly, switch Claude roles for the week | about 1 h; vigil wakes the orchestrator at 3000 s | continue a reviewer under ~150k and under an hour, else fresh | up to 6 agents in all; lowering the cap never cancels running work. Sonnet runs through Antigravity first (its own Claude pool); Opus and Fable stay on the Claude plan |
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
