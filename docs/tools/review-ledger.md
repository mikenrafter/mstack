# review-ledger

`review-ledger` is a script in the build-loop skill. It records review rounds and findings in a JSON file, scores each round against a per-concern bar, and prints the next step and the next reviewer brief.

## What it replaces

Comment count is a poor signal for when to stop reviewing: a diff with eighteen nits can be fine, and a diff with one finding can be broken. I also tried to predict when another round would pay. Across 39 labeled later rounds in six projects, no rating model beat a simple baseline at that, so rounds now stop on scores against bars, not on a formula.

## How the build loop uses it

1. `init` records the repo, the base commit, the intent and a threat model. It looks up a bar from 6 to 10 for each concern, such as legibility or error paths, from the region's shape and stage. Stage is prototype, beta or production.
2. `brief` prints the brief for a reviewer who wrote none of the code. `round --author` records every model that wrote code in the diff, and the script refuses a reviewer from that list.
3. The reviewer replies with a `SCORE[concern]: n/10` per concern and one line per finding. Each finding says whether it is needed for its bar. If a line looks like a finding but cannot be read, `round` quotes it and records nothing.
4. At least one exchange follows, where the orchestrator challenges a finding or its assumption. An exchange counts only if it ends in a change, a defended position with evidence, or a gap it had missed. Rounds reviewed by Fable, a Claude model, need two.
5. A round passes when every touched concern meets its own bar and nothing blocking is open. `next` says what to do: another round, a checkpoint, a nit cull, a step back or stop.
6. If round 3 is still below the bar, the orchestrator asks for a step back instead of a fourth round on the same approach. After round 5 in a phase, I decide. A fix round may add 200 credited core lines for each critical finding it answers. A bigger one is accepted with a warning, and the review then ends one round early: Fable at round 2, a step back after round 2, and my decision after round 4. A round after a step back has no budget. See the [line-counts reference](../../skills/build-loop/references/line-counts.md).
7. Findings with no realistic reproduction under the threat model go to a hardening stash, reviewed later at normal bars. A finding that escapes after delivery is recorded as `escaped`, and a class of bug that recurs across recent ledgers raises the bars for the files it touches.

## Setting bars

`init` suggests a bar per concern from the region's shape and stage. To judge what a reviewer was
actually briefed on, pass your own: `--bar concern=N` (repeatable) or `--bars FILE|JSON` with an
object such as `{"legibility": 7, "security": 9}`. Without `--category`, only the named concerns are
touched; with it, the others keep their suggested bars. A bar below a concern's suggestion, or an
unasked 10, needs `--bar-reason`. Hardening never lowers a named bar. When a review stops as stuck,
the message names each concern holding it, for example `testability 7 < 8`.

## Reading replies

Besides the documented `S1 [blocker|should|nit] [needed for bar: yes|no] <file>:<line> <claim>`
line and `SCORE[concern]: n/10`, `round` reads the forms reviewers have used instead:

- any letter in the id (`T1`, `F3`), and a finding in bold or as a list item;
- a heading, `### S1 [major] needed for bar: yes — <claim>`, with `Location: <file>:<line>` and
  `Smallest fix: <…>` in the lines below it;
- `R7-2: <file>:<line>: <claim>; needed for bar: yes|no`;
- a Markdown link to `<path>:<line>` as the location.

`major` counts as should. `minor` counts as should when needed for the bar, otherwise as nit.

A line that starts like a finding (a severity, a `<file>:<line>`, or an id followed by either one or
the needed-for-bar marker) but has none of these forms makes `round` exit 2, quote the line and record
nothing. Reword it in the reply file and record the round again. List items that start with a
`<file>:<line>` are exempt under a heading containing "Files read", "Evidence" or "Validation";
an id-led line is checked under any heading.

**Closures.** `S1 resolved.` or `S1 closed.` settles a finding only when nothing else is in that
sentence, with wrapped lines counted as part of it. Put evidence in the next sentence. Anything more
in the same sentence ("closed once the test runs", "resolved: in the code", a parenthesis) leaves the
finding open; `round` names such ids in a note, and you settle them with `outcome`.

## Limits and status

`next` is advice from counts. The orchestrator still checks every finding marked needed against the source. A score is the reviewer's claim, not a pass. Ledgers older than schema 2 keep the old schedule for their whole life.

Bars come from a table of shape and stage, and the script does not compute the stage. I choose it.

## Where it lives

[skills/build-loop/scripts/review-ledger](../../skills/build-loop/scripts/review-ledger). The rules are in the *[review](../../skills/build-loop/references/review.md)*, *[schedule](../../skills/build-loop/references/review-v2.md)*, *[dialogue](../../skills/build-loop/references/dialogue.md)* and *[bars](../../skills/build-loop/references/bars.md)* references.
