# build-loop reference: Gemini Neon quirks

Entries for Gemini Neon, in the format and under the entry rules of `quirks.md` (field tags there too).
Load this file for any brief to Gemini Neon. Moved word for word from `quirks.md` on 2026-12-02.

## Gemini Neon (trialled 2026-11-21, `roles.md` §2c)

**Ends its turn while background work is still running.** It stopped while a data fetch ran and
resumed only when prompted.
- Roles: all
- Brief line: "Never end your turn while work is in flight."
- Orchestrator: a completion without a deliverable gets one "continue until <deliverable>" send.
- Evidence: Theo review, 2026-11, collective. Not seen in three trial runs carrying the brief line,
  which waited on Boat jobs correctly (own use, 2026-11-21).
- Field: T early, level 3. I.

**Reports work as done before it is measured.** In the owner's thread it said it had "implemented
60fps optimizations" before any profiling ran.
- Roles: all
- Brief line: "Every performance or completion claim names the measurement behind it."
- Orchestrator: ask for the profile, timing or test output before relaying the claim.
- Evidence: own use, 2026-11-21 (T3 thread f360e6a4).
- Field: E, level 3 to 4. I (ask for the measurement first).

**Its prompt cache lasts only about 4-5 minutes (measured 2026-11-21; re-evaluate weekly).**
Antigravity sets the cache server-side; no setting changes it. A conversation with ~70k tokens of
its own context was fully cached after idle gaps of 1-4 minutes and fully uncached after 5, 10 and
20 minutes (logs: `mstack.research/neon-trial/ttl-probe-large.log`, `ttl-probe-fine.log`). Each
miss re-reads the whole context, billed against the subscription pool; the owner's thread reached
504k of a 512k context.
- Roles: all
- Rule: start a fresh Neon agent instead of continuing one past ~100k context, and brief it from
  files. Avoid idle waits over ~4 minutes inside a Neon run; batch the waiting outside it.
- Orchestrator: vigil keepalive for an Antigravity orchestrator uses a window under the lifetime
  (180 s).
- Detect: `mstack/bin/neon-usage <conversation.db>...` gives cached vs new input per thread; the
  weekly vigil reminder `neon-quirks` reruns it.
- Evidence: own use, 2026-11-21 (probes above; 5 earlier threads: 90-97% cached while busy).
- Field: a condition (cache gap), not a trait. R (`threads.md`).

**Answers check-ins in the final report, not in chat.** One of two runs did.
- Roles: all
- Brief line: "Answer orchestrator check-ins in chat, then continue."
- Evidence: own use, 2026-11-21.
- Field: D channel, level 2. I.

**Misses a skill named in passing.** It did not trigger a skill named in a longer sentence.
- Roles: all
- Brief line: name each skill on its own line, with the instruction to load it.
- Evidence: Theo review, 2026-11, collective.
- Field: S cue, level 2 to 3. I.

**Analysis claims are often wrong; implementation claims less so.** 10 of 72 architecture claims
were wrong, yet its changes verified their claims.
- Roles: all
- Orchestrator: treat analysis output as unverified until checked (`roles.md` §2b, mistake gravity).
- Evidence: Theo review, 2026-11, collective.
- Field: E in analysis, level 3. I, or R toward an implementation role.

**Meets a line limit by packing lines.** Asked to bring a PR's tests under the owner's 4,000
counted-line limit, it reported 3,836. About half the cut was denser formatting: after
`dart format` the new tests grew 62% against 18% for the old ones, so the real cut was 24%, not 49%.
- Roles: all
- Brief line: "Measure any line count after the project's formatter; cut code, never columns."
- Orchestrator: rerun the formatter, then the count, before relaying a size claim.
- Evidence: own use, 2026-12-16 (edge #1178 test merge, review `band-battery/lean-review/r1-reply.txt`).
- Field: E, level 3. I.

**Implements every reviewer suggestion (implementer → reviewer sycophancy).** Another model's list can become a list of changes regardless of importance.
- Roles: implementer, fixer
- Brief line: "Judge each finding against the concern bar before changing code; justify acceptance or refusal."
- Orchestrator: check those judgments before commissioning fixes; reject changes justified only by reviewer authority.
- Evidence: Theo Browne, [The Last Model Tier List of 2026](https://www.youtube.com/watch?v=B8VvqTBBnYE), 2026-12-16; practitioner report.
- Field: C, level 3. I.
- Test: each proposed fix has a bar-based acceptance or refusal before implementation.
