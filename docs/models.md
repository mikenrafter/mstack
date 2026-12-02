# Models: budgets, cache windows and context

The limits behind the rules in [A8 and A9](../README.md#a8) of the build loop. A session that waits past its cache window pays to re-read everything, so vigil's wake-up times sit just inside each one. Figures are from my own accounts and measurements, as of 2026-12-02.

| Model | Budget windows | Cache window | Context | Slots and roles |
|---|---|---|---|---|
| Sonnet · Opus · Fable (Claude) | 5-hour and weekly windows. Under 15% left: 5-hour, wait or shift to Sol; weekly, switch Claude roles for the week | about 1 h; vigil wakes the orchestrator at 3000 s | continue a reviewer under ~150k and under an hour, else fresh | 1 Claude worker + 1 Claude reviewer, across active orchestrator threads; only I raise it |
| Sol (Codex) | weekly only, no 5-hour limit; under 15%, switch Sol's roles for the week | about 5 min (not yet measured); vigil 270 s | continue the slice-loop thread; fresh for each review round | no cap; may run in parallel. Brief: end after the VERDICT line; heavy builds on Boat |
| Neon (Gemini 4 Neon, Antigravity) | 5-hour and weekly, switch at 20% left; the Pro plan carries about one busy Neon thread | 4 to 5 min (measured); vigil 150 s | fresh past ~100k; no idle wait over ~4 min inside a run | reviews rounds 1 to 2 and 4 to 5, never round 3 or the second-opinion pass; check its analysis claims first |
