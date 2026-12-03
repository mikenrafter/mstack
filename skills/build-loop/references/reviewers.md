# Reviewer analysis (build-loop §2a)

Before you plan a contribution or PR to a project you do not own, learn how
its maintainers review. A PR shaped to the reviewer's stated and observed
preferences gets merged; one shaped to your own habits gets a split request.

## When

- Before the plan for any upstream contribution, and before splitting or
  re-scoping an open PR after review.
- Again when the reviewer changes, or the notes are older than the project's
  last contributor-guide change.

## Where it goes

`<project>.research/review/<reviewer>-review-preferences.md` (create
`research/review/` if missing), dated, every claim linked to its public
source. One file per reviewer; a project file (`<project>-contributing.md`)
for repository-wide rules. Reuse an existing file: update it, keep its dates.

## What to read

1. The target repo's contributor guide, PR template, CODEOWNERS, CI rules and
   any review policy docs. These outrank everything below.
2. The maintainer's public review comments, split requests, closing comments
   and their own PR descriptions in the target repo.
3. The same in other public projects where they review, to see whether a
   pattern holds across projects. A repository listing alone shows nothing:
   only comments, reviews and PR descriptions count.

Use public engineering material only. No personal data unrelated to their
review practice.

## How to record it

Keep four sections apart, and label every line with one of them:

| Kind | Meaning | Weight |
|---|---|---|
| Explicit requirement | Written rule (guide, template, CI) or a direct request on this PR | Must follow |
| Observed example | What they did or asked for in a linked case | Strong guidance, not a rule |
| Owner observation | What the user has noticed, dated, attributed to the user | Guidance; say it is the owner's |
| Uncertain inference | Your reading of a pattern | Say so; never act on it as policy |

Never turn an inferred number into a rule. A line count seen once (or an
owner's sense of a size limit) is a warning range, not a ceiling; record it
as such and do not pad a PR up to it.

## How it shapes the plan

- Split by coherent concern and dependency, not by size: one behavior per PR,
  merge order and dependencies stated.
- Correctness first; optional UI and uncertain product choices last or out.
- Diff against current main before planning: omit work already merged, drop
  review findings that main has made stale.
- Align the PR's evidence with its claims: tests sit with the behavior they
  prove, each regression test names the broken implementation it rejects,
  and hardware or platform limits that tests cannot settle are stated plainly
  (static inspection is not a device test).
- Put the reviewer notes' explicit requirements into the review brief (§6) as
  checklist lines, so tier-1 and tier-2 reviewers check them too.

## Vision stance (owner, 2026-12-03)

The project file records how far the project accepts outside work, as one of
three levels, each line labelled with its kind from the table above:

| Level | Signals | Route for upstream work |
|---|---|---|
| open | guide invites PRs; outside feature PRs get merged | PR |
| steered | "open an issue first"; outside features merged after agreement | issue or discussion, then PR |
| vision-driven | guide refuses outside feature PRs, or closes them as "not our direction" | small RFC; no PR unless asked |

An inference alone never sets a level; it needs an explicit requirement or an
observed example. Re-check the level with the rest of the file.

On a vision-driven project, bug fixes still go to a PR. Everything else (features,
design and behaviour changes) takes the small-RFC route:

1. Search issues and discussions in the venue the guide names (t3code: Ideas
   discussions) for the same topic. Join an existing thread over opening a new one;
   the draft links it or says none was found.
2. First line: the public fork branch, linked at a pinned SHA (run `publish-scan`
   before linking it).
3. Body, short: the problem, the proposal, a demo (GIF or screenshots), a short
   technical-merit section, risks. Longer detail goes in a collapsed section.
4. Draft it, show the owner, post only after the owner's OK
   (`no-unsolicited-upstream`). Add a re-check date; a stale RFC is noticed, not
   rebased forever.

Phases for RFC work (owner, 2026-12-03): run it as a pilot (pilot bars). Run the
structural phase only when the feature changes a stored data format, a protocol or
IPC contract, or concurrency and lifecycle, where a rough pilot could mislead the
RFC's readers about feasibility. Never run hardening for it; hardening opens only if
upstream asks for a PR. Upstream often ships its own version or the owner moves
on; an early feature and shared ideas are the goal.

Test: the next upstream feature plan for a vision-driven project records the
level with linked evidence, and its first step is an RFC draft that meets 1–3.

Example: `/home/mini/Documents/repos/edge.research/review/abdul-review-preferences.md`
(OpenStrap/edge #669 and #620, OpenStrap/analytics #96, thesolvent/solvent #14
split into #104–#107).
