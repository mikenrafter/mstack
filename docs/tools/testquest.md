# Test Quest

Test Quest gives me `tq`, a linter for hollow tests: tests that pass even when the code they test is broken. It reads the tests, not the code. It also replays the fault a test says it catches.

## What it replaces

Agents write many tests that pass whatever the code does, because a green test looks like progress. A test may run code and never check a result, hide its only check inside a branch it can skip, compare a value with itself, or compute its expected value with the helper it tests. In a blind test, a model that read 78 shuffled tests with the source caught most tests with no check or a skippable one, missed most subtler defects and flagged 2 of 40 clean tests. tq makes each pattern a rule with a measured hit rate.

## How the build loop uses it

1. Red, the model that writes tests before the code, writes each slice's tests. Each test names the wrong code it should catch in a `# catches:` comment, with a patch that applies that fault.
2. `tq slice check` gates red's tests. Each changed test must pass lint and must fail on an assertion, not on an error, with the fault applied.
3. Green writes the code, with red working up to two slices ahead.
4. `tq mutants check` replays the pinned faults against green's code. Every named fault must fail its test, and at least one must change real logic rather than delete a button.
5. `tq lint` can run on changed tests at any point. Gating rules fail the build; advisory rules only point things out. Both are listed below.

Each rule is measured on my repos and 30 public ones. A model judges samples of what the rule finds as real, intended or false. A rule blocks unless repos where under 15% of findings are real outnumber the rest two to one, counting only repos with at least eight judged findings. Below that it only warns. In the latest rounds, a second model cut the judged-false findings in a Java and Python sample from 61 to 5 without losing a real one.

## The rules

A finding can be silenced for one line with `# tq: allow RULE REASON` (`//` in Rust and TypeScript), and the reason must be at least three words. The silenced row still shows in the JSON output as suppressed.

### Gating: these fail the build

| Rule | Flags a test that |
|---|---|
| `no-assert` | runs code but never checks a result, a failure helper or an expected exception |
| `guarded-assert` | only checks inside a branch or loop that can run zero times |
| `absence-no-control` | checks that a recorder, collector or detector stayed empty, with nothing showing it can ever record |
| `removed-absence` | only checks that a name, path or markup the change removed is gone, so code that does nothing passes (pilot, `tq lint --since`) |
| `self-compare` | compares an expression with itself, such as `assert port == port` |
| `const-truth` | asserts something always true, such as `assert True` or `assert x == 1 or True` |

### Advisory: these point things out

| Rule | Flags a test that |
|---|---|
| `no-crash` | only checks that a call finishes without throwing, panicking or hanging |
| `micro-snapshot` | makes three or more substring checks on one output, where one golden of the whole text shows drift better |
| `nondistinguishing-literal` | uses inputs that cannot tell a right implementation from a common wrong one, such as a palindrome in an ordering test |
| `self-derived-expected` | takes its expected value from the code under test or its rendered output |
| `implementation-selector` | finds an element only by a CSS class, not by a role, label or text a user sees |
| `unawaited-navigation` | reads `location.hash` or `history.state` right after a click that navigates back asynchronously |
| `swallowed-assertion` | puts its final assertion in a `try` whose handler catches the failure and carries on |
| `misordered-expected` | swaps the expected and actual slots, so a failure reports the wrong value as intended |

### Witness and diagnostics

| Rule | Reports |
|---|---|
| `missing-witness` | (from `tq witness`) a conditional test with no proof that its condition is ever reached, such as a `# reaches:` note naming another test |
| `invalid-suppression` | an allow comment naming an unknown rule or giving a reason under three words |
| `parse-error` | a file tq could not parse or decode; it cannot be suppressed |

Each rule recognizes a handful of code shapes in tests. A larger project of mine, not public yet, grows that vocabulary of recognizable shapes far beyond tests and uses it to walk a reviewer through a change.

## Limits and status

It is early. The public README documents Python and Rust, with C through the ast-grep engine. The engine, the measurements and the gates for Python, Rust, TypeScript, Dart, Kotlin and Java are on a branch. The main branch still has the older engine, and the release is pending.

Static checks miss dynamic assertions behind indirect calls, and flag intended patterns until you suppress them with `# tq: allow RULE REASON`. The public README's rules were tuned on one corpus of 13 repositories, and `const-truth` had no hits there, so its accuracy is unmeasured. `tq log` does not yet record test runs, escaped bugs or cost.

## Repository

[github.com/mikenrafter/testquest](https://github.com/mikenrafter/testquest). MIT.
