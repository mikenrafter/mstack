# Lexicon

Terms used across mstack whose meaning an agent cannot guess from the word. When two terms are easy to confuse, the entry says how they differ.

## Rituals

**Retro.** A look back over agent sessions, review ledgers and the owner's PR comments since the last retro, to find what in the environment let problems through (`skills/retro`). Two a week per project, from vigil reminders: one on Tuesday or Wednesday, one on Friday or Saturday. It proposes fixes and applies none.

**Practice digest (the Friday check-in).** The weekly `practice-watch` run on Fridays. It reads what the engineers the owner follows have published, compares it with mstack, and proposes changes. It also holds the *claim to test*: one widely repeated claim and the cheapest check that could change our mind. It is not a retro. A retro looks at our own sessions; the digest looks at outside work. A Friday retro and the digest are separate runs, even on the same day.

**Practice questions.** Four questions about a finished run: where it diverged, how to name the mistake, what drill would help, what practitioners and papers offer (`skills/retro`, "Practice questions"). They are asked in every retro, and after a run when the `practice-questions` reminder is due.

**Going cold.** Ending a session whose work is done: cancel the holds (`vigil cold`), queue one `/compact` carrying a BabelTele summary, end the turn. A final message alone is not going cold (`skills/vigil`).

**Read-back.** The rule-edit check defined in [AGENTS.md](../AGENTS.md#writing-a-skill): three fresh agents receive only changed text and a concrete situation; results go in `mstack.research/skill-readback.md`.
## Build loop

**Orchestrator, implementer, reviewer.** The build-loop roles (`skills/build-loop`). The orchestrator writes specs, prompts and mock-ups, verifies, commits and talks to the owner; it writes little code. Implementers write red tests and green code. Reviewers score fix rounds.

**Opus, Sonnet, Fable, Sol, Neon.** Agents by model: Opus is the Claude orchestrator; Sonnet is a Claude implementer; Fable is the Claude ship-decision reviewer; Sol is the Codex (OpenAI) agent, used as implementer and reviewer; Neon is Gemini through Antigravity, used as a reviewer and for legibility reads.

**Red and green.** In a slice, red writes failing tests from the agreed behavior, and green writes the code that makes them pass.

**Holdout.** A test red writes but green cannot see during the implementation round. Holdouts are sealed with age in the research sidecar and run from outside the implementer's checkout. They join the checkout as ordinary tests when the slice moves to review, whatever the concern bar (`skills/build-loop/references/holdouts.md`).

**Concern bar.** The quality bar for one concern (durability, security, UX and so on) in a feature, an integer from 6 to 10, usually 7 or 8 (`skills/build-loop/references/bars.md`). At 9 or above the orchestrator steps in on every slice and holdouts are never shown during implementation.

**Core lines.** Added code lines in source files that are not tests, fixtures or generated (owner, 2026-12-17). Every 2 added comment lines take 1 off and every 3 added blank lines inside a method or class body take 1 off. One counter in checkset, `scripts/core_lines.py`, makes every line count (`skills/build-loop/references/line-counts.md`).

**Large fix round.** A review fix round whose credited core lines exceed 200 per critical finding it answers. It is accepted with a warning, and the review ends one round early; a round after a step-back is never large.

**Structure concern.** The scored concern for a change's shape: p80 caller knowledge, repeated call chains, whose boilerplate, and how hard a leaking abstraction is to work around. Scored at every STEP-BACK and in structural-stage rounds (`skills/build-loop/references/structure.md`).

**Quirks ledger.** The table of repeatable model behaviors that cost time or quality, each with a detection signal and a defined response (`skills/build-loop/references/quirks.md`). An entry needs two sightings, or one written report from someone the owner follows.

## Ideas

**Legible core.** A deterministic program (a measurement, ledger, index or check) that shows agents and people the state of things, so inference handles only the edge (`skills/legible-cores`).

**Attractor.** From residuality theory: a state a system tends to settle into under stress. In the backlog, the attractor work asks whether failures cluster near particular states or transitions, and how to measure that (`docs/influences.md`).

**Ergodic boundary (mstack).** The line between mstack's core and the world around it (owner, 2026-12-03). Inside: the mstack repository and its installed copies, the records it writes, the tools built for it (vigil, agentpace, Test Quest, Review Automata; each draws its own boundary at the tool), and our observations of and responses to anything outside. Outside, and so residual: models and providers (their quirks included), harnesses, upstream projects, hosts and services, the owner and other people. Classify a stressor by where the change starts. Sampling a residual stressor gives it a case, so it is not purely theoretical; it never makes it inside. A purely theoretical residue gets a response only when the response is cheap (`mstack.research/unified-fields/mstack-boundary-draft.md`).

**Pure and impure engineering.** Two ends of one dial (Sean Goedecke, "Pure and Impure
Engineering"; owner adopted, 2026-12-18). The pure end proves and seals: proofs, Truss, Bend,
concern bars 9 and 10, holdouts. The impure end ships into what exists: small-change, pilots,
sloptimize. A project starts impure, as a pilot, to surface unknown unknowns, and moves toward pure
through hardening. Practice watch tags items by where they sit on the dial.

**Pilot, not MVP.** The first impure build of a project is a pilot. Never call it an MVP (owner,
2026-12-18: "MVP is a term with historical baggage inside of the software industry, and it's one
that gets overused by certain people I know").

**Minimum necessary caller context.** How much a caller must know to use something correctly; less
is better, and it is the measure to optimize rather than how fast the thing was to write (owner
adopted, 2026-12-18). Rust's `Drop` asks the caller to know nothing, Zig's `defer` asks every call
site. Owner's example: a feature built as a series of handlers the invoker had to call correctly,
instead of a base class callers use simply, "drastically increased the size of the abstraction in
the interface and made the callers need to know a large amount". The structure concern scores it
as p80 caller knowledge; pattern-core treats it as a trait a family of patterns shares.

**Temporary backlog.** The private backlog in the research sidecar (`mstack.research/readwise/<date>/backlog.md`), not in this repository and not in `/tmp`. "Temporary" means it will move to a permanent home later.

**Research sidecar.** `<project>.research/`, the private directory beside a repository for research, retros, mock-ups and sealed holdouts. It is never pushed with the repository.

## Marker key

The README and long docs in `docs/` and `research/` may carry a small marker beside a passage, from this key only (owner, 2026-12-02; README since 2026-12-04). A marker sits beside the words, never instead of them, at most about one every four paragraphs. Replies to the owner carry none. `bin/tests/test_marker_key.py` fails on any emoji in the README, `docs/` or `research/` that is not in the key. The last four mark why a step exists, as in the build-loop diagrams.

| Marker | Means |
|---|---|
| 🧪 | a test or a check |
| ⏱ | time, or a feedback loop |
| 👤 | a decision that is the owner's |
| ⚠ | a known limit |
| 💰 | saves tokens |
| 🛡 | protects quality |
| 🧠 | keeps the work clear to a reader |
| 🧭 | sets or keeps direction |

## Sycophancy

Agreement driven by another party's authority rather than evidence. Track three directions: orchestrator → owner (worst), reviewer → author, and implementer → reviewer. The last means implementing reviewer suggestions without judging whether they warrant a change. See [model quirks](model-quirks.md).

Test: finding dispositions cite the concern bar and evidence rather than the reviewer's authority.
