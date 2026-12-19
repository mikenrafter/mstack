# build-loop reference: nitpicks (owner, 2026-11-26)

Audits, retros and research find defects in code no review ledger covers. They go to
`<repo>.research/nitpicks.md`, one entry each, never fixed in passing:
```
## N<yyyymmdd>-<n> · <one-line title>
- where: <path:line> @ <sha>
- kind: test-gap | bug | security
- fails when: <the wrong version that still passes, or the input that breaks it>
- fix: <concrete input, oracle or change>
- proven by: reading | mutation | run
- source: <report path>
- status: open | stashed <ledger> | fixed <sha> | dropped <why>
```
Review-bot findings land here too (owner, 2026-12-18: "we should also save all review bot findings
as nitpicks"): every upstream bot finding you do not fix gets an entry, declined ones with
`status: dropped <why>`, and `source:` the comment URL (`bot-triage list` gives them).
**Fable sees nitpicks second, never first** (owner, 2026-12-18: "whenever fable is pulled in, have it
do its first analysis and then have it look at nitpicks. It's important that it looks at nitpicks
later, not earlier on"). Leave the nit stash and open `nitpicks.md` entries out of every first Fable
brief; once its first analysis is in, send them in the next exchange and ask which matter.

**Hardening rounds start fresh.** The brief carries the diff, spec, bars and open finding ids, never
earlier rounds' reviews or scores: a recap raised scores on flawed code in 9 of 9 pairs (tstack #25).
Pilot and structural rounds keep the recap (owner, 2026-12-18: "that should apply but only during
hardening otherwise it's fine to leave them as they are").

`security` entries are also listed to the owner in the reply that files them. When a pilot or
hardening phase starts in that repo, copy the open entries it touches into its `HARDENING-STASH`
and mark them `stashed`.
