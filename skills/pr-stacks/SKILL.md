---
name: pr-stacks
description: >-
  Use when writing tickets or a stack plan, before filing any PR, when a diff
  passes the owner's PR size limit, or when reviewing a PR in a stack.
---

# pr-stacks

Plan the stack before the code exists. A stack cut from finished code gives
PRs nobody deployed or tested on their own (research/17). The plan is
provisional: fix the door labels and where the flags go up front; PR
boundaries may move when implementation shows a better seam. Pilots skip
the plan (they live on their own branch and never merge); write it at the
start of the structural round, when the pilot has shown where the seams
are.

## 1. Doors

- **Two-way door**: merge it, revert it, nothing is lost. Prefactors, renames,
  glossary and ADR docs, tests, additive code behind a flag that is off,
  additive schema that nothing writes yet.
- **One-way door**: hard to walk back. Migrations that transform or drop data,
  writes to stored or exported data, external API or file-format contracts,
  turning a flag on for users, new exposure to untrusted input, anything sent
  outward (notifications, emails, uploads).

When unsure, call it one-way.

Data changes are where the label needs the most care. A migration of any
kind leans one-way, but not always: an additive column that old code
ignores, with a down migration and no backfill, can be two-way; a backfill
that overwrites values cannot, even with a down migration, because rows
written after the deploy are lost on the way back. Name the nuance; never
let the label stand alone (§5).

For a data or security change at review bar 9, a two-way claim requires a
[rollback rehearsal](../build-loop/references/merge-check.md). Read the full
reference for the upgrade, previous-release and reapply checks. Loss of promised
data or access makes the change one-way. For a clearly one-way change, name its
recovery path without requiring a downgrade.


## 2. The stack plan

Written at the end of the grill (`question-everything` §6), inside the spec:

```
## Stack
1. [two-way] Extract shared editor (prefactor) — ~300 lines — blocked by: none
2. [two-way] Glossary: thumbnail diagram; ADR-0012 — ~40 lines — blocked by: none
3. [two-way] Thumbnail diagram behind `thumbnailDiagram` flag (off) — ~1,800 lines — blocked by: 1, 2
4. [one-way] Migration: thumbnail_diagram column, backfill — ~200 lines — blocked by: 3
5. [one-way] Flag on — ~5 lines — blocked by: 4
```

Rules:
- Each PR is reviewable and verifiable alone: its own tests pass and, for
  two-way doors, it can ship to the default branch without changing what
  users see.
- Keep structure changes and behaviour changes in separate PRs (Kent Beck,
  *Tidy First?*).
- One-way doors go last. More than one is allowed only when each depends on
  the one before; say why each cannot be made two-way.
- A feature flag turns one large behaviour PR into two-way doors plus a flip.
  Default to one for any new behaviour; it is the cheapest way to make a
  door two-way. See build-loop `references/scoping.md` for where the flag
  lives (in the product, at start-up, or at build time).
- Each line in the plan is one ticket and one implementer brief.

Tooling: plain git branches with `gh pr create --base <previous branch>`.
research/16 proposed a one-week jj trial; a stack is a good place to run it.

## 3. Size limit

Use [small-change](../small-change/SKILL.md) to classify the diff and choose review depth.

**Limit: 4,000 changed lines per PR without a stack plan (owner, 2026-11-18).**
The limit applies to each split section: every PR in a stack is measured on its own
diff against the layer below it, never the feature's total (owner, 2026-12-16). A feature
over 4,000 lines splits into more stacked layers; that is not a size problem to ask about.
Test: a 6,700-line screens change ships as two stacked PRs of 3,546 and 3,157 lines with
no size question to the owner.
The limit only goes down. Raising it needs the owner's written reason in
`limit.json`.

Before filing any PR run:

```sh
python3 -I <this skill>/scripts/pr-size check --base origin/main
```

It counts additions and deletions, skipping lockfiles, snapshots, generated files and translation catalogs. ARB, gettext and Apple string catalogs are excluded; JSON/YAML catalogs are excluded under `locale`, `locales`, `l10n`, `i18n` or `translations`, as are Android `res/values*/strings.xml` catalogs. Executable code still counts, including localization adapters; unrelated JSON/YAML data still counts. Thus 4,600 changed lines including 700 catalog lines counts as 3,900 and passes; with only 500 catalog lines it counts as 4,100 and fails (without a stack plan).

Over-limit diffs need a `## Stack` section. Over the limit: split it, or ask the owner.
If the owner waves it through, record it:

```sh
python3 -I <this skill>/scripts/pr-size override --reason "<owner's words>"
```

`pr-size report` shows overrides in the last 30 days. build-loop prints it at
session start, so the owner sees how often the limit was skipped.

## 4. Two kinds of questioning

Two words, two jobs. Do not mix them up.

- **Grill**: before code, for alignment. The agent asks; the owner decides.
  Lives in `question-everything`.
- **Teach-back**: per PR, for comprehension. The agent asks the owner to
  explain the change back in their own words, then checks the answers
  against the code.

The teach-back uses the PR body's **Review check** (§5): the same
questions serve the reviewer in the PR and the owner in chat. Depth follows
the door:

| PR | Teach-back (owner, in chat) | Owner review |
|---|---|---|
| Two-way door | 3 of the Review check questions, answered in one batch | Optional |
| One-way door | All 10, one at a time on any wrong answer | Required before merge |
| The stack plan itself | Grill it once, before the first PR | Required |

Questions cover behaviour, risks, edge cases and architectural impact (what
the change commits the codebase to, coupling, invariants), not trivia: what
the code does in a case the PR changes, what breaks if a named line is
removed, which invariant a test proves, how to undo the PR.

Before posting, the drafting agent answers every question itself, from the
code, as a real review. Report any defect, flaky behaviour or undocumented
assumption to the owner; by severity, fix it before posting or write it
into Known limits with file:line. Never drop one silently.

A wrong answer from the owner is a finding against the code or the PR
description before it is a gap in the owner's knowledge: unclear code, a
missing test name, or a PR body that hid the point. Fix those, then explain.
Record the owner's answer, or the fix a wrong answer led to, under that
question in the Review check.

## 4a. Show the journey (owner, 2026-11-19)

Reviewers learn more from how a design was reached than from a polished
result. Be explicit about the journey in every PR.

- **Commits.** Reworking commits so a reviewer can follow them is good:
  keep doing it. What must not happen is the journey disappearing; it lives
  in the journey file and the PR body even when the commits are reworked.
  Where the fork already has clean history for the change, carry those
  commits over as they are.
- **Keep the record while you work**, not at PR time: per feature, a journey
  file in the research directory (`<project>.research/journey/<feature>.md`)
  that lists each mock-up version, pilot, review round, owner decision and
  dropped option with its reason, as it happens. Mock-up `PROVENANCE.md`
  files and decision logs feed it.
- **In the PR body**: an open "How we got here" and a collapsed Journey
  (§5), citing donor commits, pilot branches and mock-up
  versions by SHA or link.
- **Mock-ups as images.** Show each mock-up version that matters as a PNG
  or GIF in the PR body, so reviewers never have to open HTML to follow the
  story. Host the images, and the HTML mock-ups for reference, on a sidecar
  branch of the fork (edge: `journey-assets` on the owner's fork,
  `<feature>/` per feature), and link the images by commit SHA so they
  never change under the PR.

## 5. PR body

**Project template first.** Before drafting, look for the project's own PR
template (`.github/PULL_REQUEST_TEMPLATE.md`, `.github/PULL_REQUEST_TEMPLATE/`,
`docs/pull_request_template.md`, `PULL_REQUEST_TEMPLATE.md`) and rules in
`CONTRIBUTING`. When one exists, its headings, checkboxes and order win:
fill every section it asks for, put each part below under the heading that
fits, and add what is left at the end. Never delete a template's checkbox;
leave it unticked and say why. Record per-project PR rules in
`<project>.research/pr-template.md` when they go beyond the template (the
edge project's `RULES.md` is an example).

**Door label.** Every PR is labelled `door: one-way` or `door: two-way`.
Apply it as a GitHub label in the owner's repos (create the label if it is
missing); in a repo where you cannot add labels, the Door line below
carries it.

Read the full [PR body template](references/pr-template.md) for the fallback
required sections, their order and drafting prompts. Copy it when the project
has no template.

Keep the user outcome, why, journey summary, door explanation and known limits
open. Give the header lines a plain gloss. Remove the first-line draft reason
when marking the PR ready. Use compact impact rows when they help review. For a change with meaningful
rollback risk, name the shared paths affected, the symptom that triggers
rollback, and the steps to roll back or recover.

Put captioned screenshots or GIFs under Media for UI changes. Identify the
build, capture method and synthetic data where relevant. When missing and zero
are distinct, show how the UI represents each and what gets stored.

Under Tests, give the command, conditions and observed results. When comparing
runs, name the exact base and head and give passed, skipped and failed counts.
Report rollback rehearsal results there too, including any loss or unexercised
paths. Name remaining device coverage.

Before the body goes to the owner or upstream, run `scripts/pr-body-check BODY.md --repo DIR` and fix every finding. Pass `--ui` for UI changes, `--draft` for drafts, and `--provenance` when the repo requires it and CONTRIBUTING does not mention AI.

When the PR head changes, refresh the change size, the test counts, and
each Review check Hint link and Answer.

### Review check

Use the nested structure in the template. Each of the ten questions has a
collapsed Hint linking to specific lines at the PR head and a collapsed Answer
with three facts worth one point each. Add a collapsed Owner entry after the
teach-back, with their answer or the commit that addressed it (§4).
