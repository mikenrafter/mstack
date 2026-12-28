# build-loop reference: Astra 6.3 quirks

GPT-6.3 Astra only. Owner-reviewed 2026-12-28; the visual-motif entry was dropped at that review.
Entries follow `quirks.md`; the structure follows `quirks-sol.md`.
Local observations concern Astra as a reviewer. Proposed brief lines below
are interventions to try; only the cited severity and final-check instructions
have local before/after reports. No controlled comparison isolates their effect.

The source ledger (`mstack.research/dequirk/astra-6.3-sources.md`)
records provenance, round counts and limits. Read it in full when checking an entry's evidence.

## Astra 6.3

**Can report a plausible concern without establishing that it needs fixing.**
Strong defect-finding still needs an explicit threshold for blocking a change.
- Roles: review
- Detect: a finding lacks a reproducer, a violated requirement, or a reason the
  affected program is plausible in this project. A large finding count alone
  does not establish this quirk.
- Brief line: "A must needs a reproducible violation of a named requirement
  through a plausible project change or a cheap route a reviewer could miss.
  Give the fixture, result, known-good control and impact. Put experimental,
  runtime-rejected or contrived routes below must. Say when the remaining risk
  is acceptable."
- Orchestrator: judge each finding before commissioning a fix. Preserve
  rejected candidates and counter-evidence. Keep genuine regressions blocking.
- Evidence: Theo Browne, [holy sh*t, they're back](https://www.youtube.com/watch?v=yvVo3eq0UKE&t=303s),
  2026-12-11, segment 05:03 to 06:18. He explicitly attributes review
  over-reporting to 6.3. Practitioner report, grade C.
  Local edge r4 brief (`edge.research/restructure/build/brief-recheck-s01-r4-astra.md`)
  adds severity discipline; r4 report (`edge.research/restructure/build/recheck-s01-r4-astra.txt`)
  retains two musts backed by stable Dart analysis, execution and full-app
  bypasses. R5 to r7 distinguish musts from narrower shoulds. Those reports
  support calibrated severity, not a claim that earlier findings were false.
- Sol overlap: evidence and acceptance checks are useful to both. Sol's file
  does not establish the same review-over-reporting behaviour locally.
- Field: E evidence and impact, level 3 when it causes an unnecessary fix round. I.

**Broad re-check instructions can keep opening adjacent lines of investigation.**
Each fix can reveal another genuine gap. Without an explicit final boundary,
review and repair can keep growing around the same mechanism.
- Roles: review
- Detect: successive re-checks add new finding families; the review's fixture
  set grows while the acceptance decision stays implicit.
- Brief line: "Review only <base>..<head>. Re-run <open findings> plus one fresh
  variant each and a small regression sample on the changed paths. Do not open
  new lines of attack beyond those paths. If remaining risk meets <acceptance
  bar>, say PASS, record nonblocking follow-ups, and end after the handoff."
- Orchestrator: use broad independent probes for the first review. For a final
  re-check, name the open findings, changed paths, regression sample and
  acceptance bar. Assess whether the recurring failures call for a simpler
  implementation before funding another patch round. Preserve fixture-driven
  findings rather than dismissing them as review noise.
- Evidence: own-use reports, grade C, edge S01 initial review plus r1 to r8,
  inspected 2026-12-28. Must counts were 8, 6, 5, 5, 2, 2, 2, 1, 0.
  Independent head-fixture counts included 114 in r4, 147 in r5 and 206 in r6.
  The briefs explicitly invited new bypass attempts through r7.
  The r8 brief (`edge.research/restructure/build/brief-recheck-s01-r8-astra.md`)
  narrowed scope; the r8 report (`edge.research/restructure/build/recheck-s01-r8-astra.txt`)
  passed with one should and 57 fixtures on each revision. Testquest likewise
  reached PASS in its final narrow r8 check (`testquest.research/reviews/recheck-r8-astra.txt`).
  Fixes and scope changed together. These sequences do not prove a prompting
  effect or disobedience in earlier rounds.
- Sol overlap: both benefit from an explicit stopping condition. Sol's
  post-verdict overrun is a separate observation; these Astra reports do not
  establish that it kept running after its verdict.
- Field: S review scope and T stopping, level 3 when it adds an avoidable round. I.

**Can stop short on an ambitious long-running goal.**
- Roles: green, fix, optimisation
- Detect: the requested outcome remains unmet when it reports diminishing
  returns or completion. Compare the result with the agreed measure.
- Brief line: "Goal: <observable outcome>. After each bounded attempt, record
  the measured change and next candidate. If the goal remains unmet, report
  partial completion and the limiting evidence. Ask the orchestrator to choose
  another bounded attempt or a handoff."
- Orchestrator: retain measured progress between attempts. Choose a bounded
  continuation or reroute based on evidence from the same task. Treat code
  deletion and runtime performance as separate measures.
- Evidence: Theo, 2026-12-11, [07:41](https://www.youtube.com/watch?v=yvVo3eq0UKE&t=461s)
  and [20:46 to 21:07](https://www.youtube.com/watch?v=yvVo3eq0UKE&t=1246s).
  His deletion task reached about 9.5% against a 50% goal; Neon reached 35%.
  Practitioner report, grade C, with no published controlled data.
  Local reviews demonstrate extensive probing, not an early stop. Their
  test durations cannot establish Astra's elapsed run time.
- Sol overlap: shared need for explicit outcomes and handoffs. Sol's documented
  stopping problem runs in the other direction. Do not copy its timeout
  diagnosis or infer a fixed Astra time limit.
- Field: T early stopping, level 3 if it requires a rerun. I; R after task evidence.
