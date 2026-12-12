# Review rendering

Use the bundled `assets/review.html` template and `scripts/render-review.py` for
future weekly watches. Canonical JSON supplies the content; each render produces
one self-contained static HTML file. Mock-up kit serves that file and backs its
feedback and named saved answers. Preserve this format when adding content.

Keep the header, collapsible search/category/radar filters, TODO/Done/All counts,
Clarifications before Other items, and expandable idea cards. Each card shows
what it is, where we are, the next step, sources, decisions and discussion,
one explicit completion button, and collapsed original analysis. Radar entries
link to cards instead of duplicating proposals. Keep support material collapsed.
Review progress and implementation status are separate. Use the template's
mobile layout and page-flow controls; do not introduce another application.

Keep one canonical card per idea. Link radar entries to that card; retain source
analyses inside it. Explain what it is, our current position, checked evidence
and the next action. Keep requested work separate from owner review progress.

Before curating another version, export decisions from **all** its saved state
files. A later comment can be in an older page. The helper selects each named
field by `changedAt`, preserves cleared values and provenance, and records
equal-timestamp conflicts for inspection.
For equal timestamps the helper picks the highest numeric version, then the
lexicographically greatest state-file path. It records both conflicting values. This deterministic fallback
does not establish owner intent; inspect the conflict before curating that field.
Unrelated fields can proceed.

For a first watch without saved states, omit `--states`; no artificial state
file is required. Rendering requires input JSON, a new output path and
`--version`; `--date` is optional and defaults to blank. `--ledger` is optional,
including on a first render.
Reconciliation applies when saved versions exist. A Reader-only correction does
not require curating or rendering a watch. Retain an applicable dated Follow-ups
record in the Markdown archive. Article-body editing requires an actual supported
capability; highlight-note APIs do not establish one.

```sh
python3 skills/practice-watch/scripts/render-review.py --reconcile-only \
  --states '/research/review-DATE-v*.state.json' --ledger /research/decisions.json
```

Read that ledger, including feedback notes, before updating the canonical JSON.
Preserve stable card/action IDs. Curate work status from evidence; a choice or
review mark does not establish implementation. Update status, position and next
step together; retain historical prose in the source analysis. Then render a new immutable file:

```sh
python3 skills/practice-watch/scripts/render-review.py /research/cards.json \
  /research/review-DATE-vNEXT.html --version vNEXT --date DATE \
  --states '/research/review-DATE-v*.state.json' --ledger /research/decisions.json
```

The JSON has `cards`, `sections` and `notes` arrays. Each card supplies `id`,
`title`, `status`, `origin`, `what`, `position`, `next`, `sources`, `text`,
`blips`, `actions` and `reviewState`. Sources are `[label, URL]` pairs. Actions
have stable `id`, `options`, `value` and `note` fields. Blips have `id`,
`quadrant`, `ring` and `moved`. Optional `localEvidence` entries have `title`
and `content`; show excerpts instead of phone-breaking filesystem links.
Give merged actions human `label` values. Mark cards answering owner questions
with `clarification: true`; they stay together ahead of other items. Optional
`expanded: true` opens a card without changing its review progress.

Only the explicit completion button moves a card between TODO and Done;
Discuss and typing keep it in place. Undo restores only the previous review
mark; decisions and notes remain. Open
through mock-up kit and check the phone layout, counts, filters and saved notes.
The format regression renders a fresh watch, saves a later answer in an older
version, and renders the next version. It must retain that answer and explicit
Done, keep Clarifications first, leave Discuss/typing incomplete, and support
feedback and saved answers through mock-up kit. Never overwrite a prior HTML.
