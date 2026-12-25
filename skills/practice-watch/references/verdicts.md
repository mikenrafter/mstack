# Verdicts

The owner should never rule twice on the same practice (owner, 2026-12-19, on the Dec 18 review:
"I've already given my verdict on many of these practices ... we need to have more granular,
individually contextualized researchers bounded to specific tasks so that I don't have to keep
repeating myself").

`bin/practice-watch verdicts` keeps every past ruling in one ledger,
`mstack.research/practice-watch/verdicts.jsonl` (`--research` and `--ledger` move it). Each row
holds the practice key, its title, the verdict, the date, the owner's words and the source file.
Every row also carries `door` (`one-way`, `two-way` or null), `replaced_by`, `commit`
and `project`. Unknown door, commit and project values stay null; a trial does not prove
reversibility or a landed commit. Null or absent `replaced_by` means no replacement is
recorded: that ruling is its own terminal ruling, with no invented predecessor.
Review cards may supply these fields explicitly. For notes, radar rows or older
cards, put annotations in `verdict-metadata.json`: a list of objects with the exact
`row_id` (`<date>:<source>:<key>`) and the fields to add. Rebuilding reapplies those
annotations without rewriting the source or losing metadata.

## Current state trial
Run `verdicts current --project mstack --json` after rebuilding. The view keeps the latest
ruling for each practice key, then follows explicit `replaced_by` links to their terminal
ruling. Project filtering selects starting rulings before chain validation; unrelated
projects' broken chains are not checked. Explicit links may cross projects: their terminal
ruling appears even if it belongs to another project. A practice-key link targets that
key's latest ruling; an exact `row_id` targets that historical row. Copy `row_id` verbatim
from the ledger; do not split it on colons. Converging chains appear once.
Missing links, backward-dated replacements and cycles omit only the affected chain and
list its failure; other selected chains still render. JSON contains `rows` and `failures`;
the command exits 1 if any selected chain failed. The history remains in the rebuilt ledger;
the view does not delete earlier evidence. `verdicts check` still searches that history.

Trial this view for mstack from 2026-12-25 through 2027-01-08. Save the Dec 25 baseline
and the Jan 1 and Jan 8 checks in the research sidecar. For each review, record how many
cards arrive already carrying their past ruling out of all cards with a verified prior
ruling; also record total cards. Inspect candidate matches before counting them. A title
match alone does not establish that two practices are the same. Compare the fractions
and leave the result pending until those reviews happen.

## Build

`bin/practice-watch verdicts build` rebuilds the ledger from:

- the latest `weekly-review-<date>-v<N>.html` for each date: every card with a choice or note;
- every `follow-up-*.md` and `owner-notes-*.md`, one row per paragraph;
- `radar.md`, one row per blip, with its ring as the verdict.

Rebuild before every curation pass, since a review finished last week only reaches the ledger
through its latest page.

## Check

- **Curator.** `verdicts check --proposals <review>.json` lists, for every draft card, the past
  rulings that cover it: an exact id first, then titles that share rare words. The score is
  between 0 and 1; the default threshold is 0.3.
- **Topic researcher.** Give each researcher only `verdicts check --query "<topic>"` output, so
  it starts from the owner's rulings on that topic and nothing else.

For each match, decide whether it is the same practice. If it is, either drop the card, or keep
it with the line "you ruled X on DATE; new evidence: Y" and name evidence that is newer than the
ruling. A match on a different practice that happens to share words is ignored.

The matcher only finds candidates; the curator still judges each one. Add `--before YYYY-MM-DD` to
see only what had been ruled before a given review.

Test (owner-confirmed design, 2026-12-19): next week's reworded versions of the screenshot-only UI
reviewer, the base-branch gate and fix-the-generator each arrive carrying their Dec 18 ruling, and
unrelated proposals carry none. `bin/tests/test_practice_watch.py` (`Verdicts`) holds this case.

## Quiz suggestions (owner, 2026-12-24, Q-44)

Each digest adds a **Quiz suggestions** part: every `vigil quiz suggestions` line since the last digest (the
skill, the part an agent missed, the suggested change), each with a verdict as for an item (adopt, try, watch or
skip) and, for adopt or try, the skill edit in one line. Omit the part when there are none.
