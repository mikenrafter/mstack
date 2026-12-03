# build-loop reference: scope, red, spec gate, green (§3–§5)

SKILL.md §1 decides the intent and the scope. This file holds what happens
between that and the review loop (§6).

## 3. Scope and base

1. `git status --short`. Never stash, discard or include unrelated changes.
   If the change paths do not separate cleanly from other edits, stop and ask.
2. `git fetch origin`, then find the base:
   - PR: `gh pr view <n> --json baseRefName,headRefOid`. Check the branch out
     only if the tree is clean and `HEAD` is the PR head (or ahead only by this
     change). Base:
     `git merge-base HEAD origin/<baseRefName>`.
   - Local: `git merge-base HEAD origin/<default-branch>`. No remote: a base
     the user names, or `HEAD` for uncommitted changes only.
3. The change is base to working tree in those paths, plus untracked files.
   Use ONE diff command every round.
4. State intent and out-of-scope in 1-2 sentences. Run covering checks; note
   missing or pre-failing ones in the brief.
5. Fresh worktree: run project setup first.
6. Commit the current state; record the base SHA.

## 4. Red (one run)

Pilots and the low-budget fallback only. From the structural round on, red and green run in
slices instead: `references/slices.md` (owner, 2026-11-27).

One implementer run writes failing tests for the WHOLE scope, plus only the
stubs needed to compile. No behaviour. Prompt it with `test-quality`: paste
`test-quality/references/tester-brief.md` into the brief verbatim and give it the launch budget. On a
pilot, the scope is the pilot's own cases (`references/scoping.md`).

Verify the red gate yourself:
- tests fail on assertions, not on compile or import errors;
- failures match the intended contract gaps;
- controls (tests that must stay green) pass;
- each test states its WHY, and CLAIM ids where a claim is proved;
- each test carries `# catches:` naming a plausible wrong implementation it
  fails; none nameable means likely tautology (`test-quality`).
- each test of the form *when X, then Y* has a `# reaches:` note. Use
  `# reaches: <test name>` to name another test that drives the system into X,
  or `# reaches: when X, then Y` to state the distinct condition and effect in
  your own words. Use a `file::name` selector if the test name is ambiguous or
  reads like a *when X, then Y* sentence.
- no test whose only claim is that nothing crashed, unless not crashing is the property; check the
  result instead (tq `no-crash` advisory).
- text output (advice, messages, reports, prompts) is pinned by one golden of the whole text or by an
  invariant, not by a growing row of substring checks; each fix round must not add one more `assertIn`
  for the phrase it just changed (`test-quality` mode 13). A golden moved by a change the owner asked
  for needs no second approval; any other regeneration does;
- `tq lint --since <base>` shows no gating rows on the new tests (`test-quality` §4a); log it
  with `tq log lint --since <base>`.

Commit red with a `Test-Phase: red` trailer, then `tq log record --since <base>`. Green,
white-box and fix commits carry their own `Test-Phase:` trailer the same way.

## 4a. Spec review gate (before green)

Load `question-everything`. Before the spec is written, interview the designer
and yourself (its §1–§3) on states, edges, data lifecycle, precedence, safety,
checklists and reuse. Push back until the detail is high-fidelity.

After red is committed, send the spec, the red tests and the checklists to
a reviewer that did not write them (Sol when Sonnet wrote red, else Neon or Opus). Paste `test-quality/references/tester-brief.md` into its brief. Ask it also to write short wrong implementations that pass
the red tests; each one is a missing test. Fix the spec and red tests, then
re-verify the red gate. At most two spec rounds; anything still open becomes a
logged default (§1a). Then start green and the review loop (§6). On a pilot the
gate may run alongside green (`references/scoping.md`).

## 5. Green

Batch size follows §2. Each prompt carries: what earlier phases did (commit
SHAs, report paths), file pointers, decisions, the remaining red tests, and
"stop when" criteria. The implementer writes its report early and keeps it
current, so a cut-off run leaves one.

Prefer a type-level fix to a runtime check (`technical-excellence`).

Verify between phases with the project's runner, on touched suites plus
guards. Commit each phase before the next.

**Spot mutations.** After green, replay the `# catches:` wrong implementations with
`tq catches` (and `tq log kill`), and check the matching tests go red. Then run the white-box pass
(`test-quality` §4): read the code, add a test at each part that is not obviously
correct, within the launch budget. A green implementer that
edits a red test says so in its report; the edit becomes a review finding.

**Real-path coverage (owner, 2026-12-03).** Every interaction a change adds is exercised by an
autonomous test that runs the code path it ships on. Unit and component tests with mocks are the
default. Add an end-to-end test on the built app (emulator, simulator or browser, asserted by
machine through the UI tree, state and logs, never by a person) only where those cannot reach the
path: build-time transforms (worklets, compilers), native gesture or keyboard arbitration, platform
bridges, real navigation. Before shipping, list each added interaction with the test that covers
it; an interaction with no test that runs its real path blocks delivery. Test: the composer-gestures
pilot's list marks the thread-switch drag as needing an end-to-end test (its worklet transform is out
of the unit tests' reach), that test fails on the build that crashed the owner's phone and passes on
the fix, and the scrub maths and badge counting stay unit-tested with no extra emulator test.

**Commit hygiene.** Check `git diff --cached --stat` before every commit; in
a shared tree use `git commit --only -- <paths>`.

**Crash or cut-off.** If a run dies or ends without a report, read the diff,
run the tests and judge the state yourself. Do not trust silence or a stale report.
