# Review rendering

Use the bundled `assets/review.html` template and `scripts/render-review.py` for
future weekly watches. Canonical JSON supplies the content; each render produces
one self-contained static HTML file. Mock-up kit serves that file and backs its
feedback and named saved answers. Preserve this format when adding content.

**Copy state** copies the current answers and completion marks even when the kit is disconnected.
When handed a pasted copy, save its fenced JSON as a state file and include it in `--states` when curating.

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

## Layout v2 (from Dec 18, 2026)

The template builds on the earlier one; it keeps the header, filters, counts, card layout and saved
answers, and adds the parts below. Build each new review on the last template rather than starting
over (owner, 2026-12-18: "I want to be building incrementally on each template rather than starting
from scratch").

- **Six sections, about 40 items** (owner Q-18, 2026-12-18: "Keep v2's shape (4 fixed + 2 themes,
  ~40)", "yes, 6 total"). `review.cardSections` lists them in order. Copy the four fixed sections
  (Retro, Workflow improvements, Worth reading, Problems people hit) and the two theme colours from
  `assets/sections.json`, so each section keeps its colour and icon week to week. Cards carried over
  from earlier in the week go in its `decided` section, marked Done.
- **Retro first.** The required weekly retro is merged in as the first section: one card for the
  week's successes, one per agent failure and one per owner-side finding. Frame owner-side findings
  as "Fix, not blame" (owner, 2026-12-18).
- **Worth reading has two groups.** Set `group` on each card to `reader` (articles, posts, talks,
  videos, podcasts, papers) or `distil` (repos, pull requests, skills, specs, docs), and give each
  group the choices `sections.json` lists for it. Repos and skills are not Reader material (owner,
  2026-12-18: "These aren't really reader artifacts and are more so pieces that I distill into skills
  that I then construct for my agents"). Any section may list `groups` [{id, title}]; the page shows
  a heading per group and hides it when filters hide all its cards.
- **Every decision is a set of checkboxes.** Give each action `multi: true`. The page names each box
  `<action id>--<option slug>` (lowercase, other characters collapsed to `-`), and the renderer
  restores saved ticks into `action.checked` and lists them in `ownerChoices`.
- **Card text.** `teaser` is the one-line summary under the title. `fields` [[label, text], …]
  replaces the default What this is / Where we are / Next step.
- **Charts of the week.** `review.charts` is a list of {title, rows, max?, legend?, caption}. Each
  row is {label, segs: [{name, value, colour}], text}, or {label, none: "why there is no value"}.
  `chartsLead` introduces them. The page adds a live "This review, by section" chart.
- **A new version for every submission.** When the owner submits from the kit, render the next
  version with every earlier state file passed to `--states`, so the reopened page shows the answers
  already given (owner, 2026-12-19: "Every time I submit you a mockup, send me a new one with the
  updated state").
