# Practice radar

| id | quadrant | ring | evidence | next check | revisit |
|---|---|---|---|---|---|
| independent-oracles | tests and diagnostics | Assess | 2026-12-13 local accounting replay, grade D anecdote; owner approved the narrow build-loop trigger after repeated defects | Compare independent spec-derived reference tests with implementer-written property tests and ordinary red/green alternation. Measure defects discovered, spec disagreements and added model time; include a case where no extra oracle is needed. | Next practice digest |
| review-line-budget | delegation and feedback | Trial (new) | Owner decision 2026-12-17 (sycophancy and review budget, SB 2-4, SB 3a, SB 7, SB 8): one line counter with comment and in-body blank credits (`core_lines.py`), a soft fix-round budget of 200 credited core lines per critical finding, one round fewer after a large fix round, `comment-density` readability errors, and pr-size caps of 2,000 core and 3,500 test SLOC; no local outcome yet | At each Friday digest: large fix rounds and whether ending one round early lost a real finding (adverse outcome); rounds and reviewer time saved; fixes shrunk or split; density errors raised and how many were worth fixing; PRs split by the new caps; refactor-only signoffs from `pr-size report` | 4 weekly digests (2026-12-18 to 2027-01-08); then Adopt, Hold or adjust with the owner |

The narrow repeated-mechanism rule is adopted in [build-loop](../../skills/build-loop/references/review-v2.md#step-back).
Wider use remains an open question. This row queues that comparison; it does not claim a general benefit.
