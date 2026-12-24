# Verdicts

The owner should never rule twice on the same practice (owner, 2026-12-19, on the Dec 18 review:
"I've already given my verdict on many of these practices ... we need to have more granular,
individually contextualized researchers bounded to specific tasks so that I don't have to keep
repeating myself").

`bin/practice-watch verdicts` keeps every past ruling in one ledger,
`mstack.research/practice-watch/verdicts.jsonl` (`--research` and `--ledger` move it). Each row
holds the practice key, its title, the verdict, the date, the owner's words and the source file.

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
