---
name: retro
metadata:
  emoji: "🔙"
description: >-
  Use when a vigil retro reminder fires, after a large piece of work or a
  merged stack, or when the owner asks to look back over agent sessions and
  review findings.
---

# retro

Every review comment is a hypothesis about what in the agent's environment
let the problem through. A retro tests those hypotheses and fixes the
environment, not the one instance.

## 1. Scope and budget

A retro examines two sides: what the agents did and what the owner did. Both are causes, and the
owner's habits get the same evidence and the same ranking as the agents' (owner, 2026-12-02).

Default scope: sessions and PRs in the current project since the last retro
(`<project>.research/retro/` holds earlier ones). Check headroom with
`adaptive-hardening`. Without a spend grant, run `lean`: one project, one
pass, transcripts sampled. Read raw transcripts with subagents that have a
fresh context; never pull them into the main session whole.

## 2. Inputs
- Read both hosts' agentpace stores and transcript indexes: follow [host pulls](../practice-watch/references/estimates.md) in full for collection and failures, subject to the authorization boundary below.
- Reuse the host-pull report from the most recent Friday practice digest if it is at most 7 days old and has at least one readable host row. An `estimates failure` report with no readable rows does not count for reuse. Only the delegate started by the Friday practice digest may start without asking. A separate retro never starts a void delegate without the owner's approval.

- Claude Code transcripts: `~/.claude/projects/<dir>/*.jsonl` for the project
  and its worktrees. Codex: `~/.codex/sessions/`.
- `skills/build-loop/scripts/transcript-check` for agent-cap and keepalive
  breaks.
- Review ledgers (`review-ledger`) and `HARDENING-STASH` entries.
- The owner's PR review comments: `gh api repos/<o>/<r>/pulls/<n>/comments`
  and `.../reviews` for PRs merged in scope.
- Teach-back misses from `pr-stacks` §4.
- `<project>.research/retro/practice-notes.md`: answers to the practice
  questions since the last retro.
- Skill-change suggestions from vigil quizzes: `vigil quiz suggestions` (each names the
  skill, the part an agent missed and a one-line change). Route each like a cause (§4).

## 3. Find causes

Read [delivery and fix history](../build-loop/references/fix-history.md) in full for contributor history, overlapping categories and unknown links.

Group findings by family, not by file. For each family, find the cause: a
missing check, a rule nobody reads at the right moment, a doc or existing
code that teaches the rejected pattern, a skill step that is missing or
wrong, or context loss at compaction. Count instances in the codebase as well
as in the sessions; a pattern with thousands of existing instances needs a
baseline, not a rule.

### Acceptance and checker weakening scan

Inspect sampled relevant commits for weakened acceptance conditions or checkers:
assertions removed or loosened, checks bypassed, expected outputs changed to
match a defect, or coverage narrowed. Report the before/after diff, its commit
and requirement, and the consequence for what can pass. Distinguish a supported
contract change from unexplained weakening; keep intent and consequence unknown
where evidence is missing. State sample coverage and whether nothing was found.
This is a scan and report only. It adds no restrictions, enforcement or checker
changes; propose any further action for the owner to decide.

### Practice questions

Ask these in every retro, and on the run just finished when the
`practice-questions` reminder is due (it shows when going cold and after the
last bot pass on a PR marked ready):

- What did we expect? At which step did the run diverge, what did we do next,
  and what did the detour cost? Link the trace.
- What trigger, action, and consequence can someone else observe? Where would
  this same mistake show up in another project? What would detect or prevent
  the whole family?
- For a rare, consequential failure seen more than once, what small drill
  would let us practice it on another project and check that the skill
  transfers? Then propose the ratchet or check that removes the category from
  every project (`ratchets`).
- What do experienced practitioners and relevant papers offer that we can
  try? Use an LLM to find leads and challenge the account. Ask a practitioner
  directly when their feedback would settle an open question.

### Repeated command failures

The session transcripts already record every command and its exit status. Mine
them; do not ask agents to wrap commands. Look for a command that failed and a
later variant that succeeded in the same session (Cargo and Boat first), group
them by normalized command and error, and compare counts with the previous
retro. Separate real failures that the agent fixed by editing code; they are
not quirks.

The pilot tool is Inspect Scout (`scout import claude_code`; Codex sessions
need a small converter). Use text-pattern scanners for the counts and a
model-based scanner only for what the patterns miss. Keep its database in the
research sidecar. For each candidate quirk, keep the model and tool version,
the count across distinct sessions, a short scrubbed example, the recovery and
the time lost. Verify each against its transcript, then add it to
`build-loop/references/quirks.md` only if it meets that ledger's entry
criteria.

### Reviewer noise per model

Sum `review-ledger status` across the period's ledgers. For each reviewer model, report the share
of findings that ended fixed against disagreed, declined or discarded, and the mean rounds to
pass. Compare with the outside references: Anthropic's review telemetry (mean 1.32 rounds to pass
after round caps and step-backs, heard through Theo) and Theo's council (scores move from ~7.5 to
~9 after two or more rounds). Propose reducing reviewer weight for a model whose noise share stands out in
`reviewer-profiles.json`. It feeds the mistake-gravity and HITL-comms scores (`build-loop`
`roles.md` §2b).

### The owner's behaviour

List the owner's decisions and habits in scope: scope, priorities, approvals, standing rules,
mid-run additions, reversals, how requests arrive (batched or mid-review), wording that agents
misread, waits the owner asked for. Estimate what each cost or saved in owner turns, wall time,
rework, and budget across Claude, Codex, Neon, and Boat. Explain why and mark estimates and
unknowns. Rank the largest costs and savings. Propose changes the owner could make, such as
batching requests or adding an acceptance test to a new standing rule, as plainly as changes for
agents.

### Outside evidence and easy wins

For each of the top three families, look for public documentation, papers and practitioners that
corroborate or contradict the claim (web search; the owner's Readwise export and practice-watch
digests first). Grade each source A to D as `research/BRIEF.md` does, with its date and link.
Then look at what other people do about the same problem and list easy wins: a practice someone
else uses that fits here with little work, credited by name and link.

## 4. Route each cause

Checks first. Prose rules did not survive compaction in the owner's own data
(research/00-index item 4).

| Cause | Fix |
|---|---|
| Mechanical: a banned API, an import shape, a file location, a syntax pattern | A deterministic check: a linter rule, clippy `disallowed_methods`, a pre-commit hook, or a CI job. Existing violations go in a baseline that only shrinks. The error message names what to use instead. |
| Judgement call | One line in the project's review standards, read by the reviewer, not the implementer. |
| Docs or examples teach the wrong pattern | Fix the docs and examples first. Agents copy what is there. |
| Skill gap or skill defect | A proposed edit to the mstack skill, shown to the owner. |
| Lost at compaction | Move the rule into a hook or the file the hook re-reads. |
| Comments hiding workarounds | Hand to `comment-audit`. |
| An agent guessed at state a program could measure, again and again | Propose a core: a tool that shows the state (`legible-cores`). |

A repo with no check covering a repeated family is itself a finding.

### Repos tidy (owner, 2026-12-17)

Run [`scripts/repos-inventory.py`](scripts/repos-inventory.py) (read-only) over
`~/Documents/repos`. Misplaced, oddly named and broken worktrees come first.
Move each movable worktree into `<project>.worktrees/<branch>` with `git worktree move`, then
`git worktree repair`; never delete one, and move a dirty one as it is. Prune
stale worktree records and remove empty sidecars; these tidy actions are authorized, not proposals. List the rest for the owner
without acting: broken worktrees that will not move, non-git folders, loose files,
orphan sidecars, and branches on the owner's remotes that are merged or idle
30 days. T3's own worktrees under `~/.t3/worktrees` stay. Test: afterwards the
inventory lists no worktree outside a `.worktrees/` folder except broken ones
named in the list.

## 5. Output

Write `<project>.research/retro/<date>.md`: families ranked by cost (rounds,
tokens, owner time), each with evidence (session ids, PR comment links,
counts), cause, and the proposed fix. Include **The owner's behaviour**, with ranked
costs and savings, their causes, and proposed changes, **Outside evidence and easy wins** and **Repos tidy** (what moved, the list for the owner). Include a **Diagrams** section: every
diagram and explainer in mstack (the README graphs, `docs/*.svg`, `docs/build-loop/`),
each marked accurate or naming what has drifted. Rebuild their agent-time rows from
agentpace that day (owner, 2026-12-04). End with a **Cores** part
(`legible-cores`, "Cores part"). Include **Host coverage**: both host rows, failed reads and coverage gaps.
Propose cause fixes; do not apply them. Repos tidy's authorized moves and cleanup are exempt. The owner picks
what to do. Issues, PRs and upstream reports need approval
(`no-unsolicited-upstream`). After the owner decides, record the outcome and
run `vigil remind done <id>` if a reminder started the retro.
