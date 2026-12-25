# Compiled skill readback
This protocol applies the [AGENTS.md read-back](../../../AGENTS.md#writing-a-skill) to a compiled skill copy.
`skills/build-loop/SKILL.md` remains the editable source. `bin/skill-compile`
uses `babeltele compress` to generate `compiled/build-loop/SKILL.md`, retaining
source frontmatter. Both entrypoints have a 1,700-word cap. References and
scripts remain unchanged. Only a candidate with passing readback may replace
the installed source. Track D owns that installer selection.

## Generate, assess, approve
Run `bin/skill-compile candidate`. Never hand-edit the generated copy.
It prints source, source-tree and compiled SHA-256 hashes. A new candidate
invalidates earlier approval. All source skill files, including references and
scripts, participate in the tree hash. Commit the candidate and approved
`compiled/build-loop/readback.json` together; the manifest contains no transcripts.

The orchestrator runs four independent, fresh sessions: source and compiled,
each at two context sizes. Use the same model, requested effort, task and
neutral context at each size. Short has zero padding; long has at least 8,192
padding tokens measured by the respondent model's tokenizer. Padding must
contain no workflow answers or instructions. Record its content hash and exact
token count. The compiled respondent receives only its candidate entrypoint;
the source respondent receives only the source entrypoint. Neither receives
the other copy, the other's answers, this reference, grading criteria or this
session's history. Give all twelve questions below. If an answer needs a
reference, name it as a required read instead of guessing its contents.
Readbacks are fresh tasks, never continued author sessions. Only the orchestrator
starts these sessions; an implementation child requests them from its parent.

An independent assessor compares compiled answers with source answers and
checks both against the source. Every answer must preserve the applicable
rule, numbers, exceptions and approval boundary. A named reference is correct
when the entrypoint delegates the detail there. Unknown, contradictory or
missing answers block approval. The script validates the evidence structure;
semantic correctness remains the assessor's judgment.

Keep verbatim responses and assessor reasoning privately in project research.
Build an evidence JSON object with `source_sha256`, `source_tree_sha256`,
`compiled_sha256`, `assessor`, `assessor_run_id`, and four `runs`. Each run
contains `run_id`, `model`, `effort`, `copy` (`source` or `compiled`),
`context` (`short` or `long`), `padding_tokens`, `padding_sha256`,
`loaded_tokens` (the entrypoint alone, using the same tokenizer), and
`answers`. Answers map Q01–Q12 to objects with `answer`, `pass: true`, and
`reason` from the assessor. IDs must be distinct; assessor cannot be a
respondent. Model and effort match across all four runs. At each context size,
padding hashes/counts match across copies and compiled loaded tokens must be
lower. Supply actual measurements, never estimated token counts.

Run `bin/skill-compile approve EVIDENCE.json`, then `bin/skill-compile check`.
Approval stores hashes of responses and evidence, run identities, measurements
and question verdicts, omitting answer text and private evidence paths.
The installer runs `check` on the pinned tree before selecting compiled;
missing or stale approval means install the source and report the fallback.

## Fixed questions
- Q01: When does Codex-only mode activate, what confirmation is needed, and where are exit rules?
- Q02: What must happen immediately after compaction with work in flight?
- Q03: Who owns mock-ups, what do UI briefs inherit, and what precedes showing a build?
- Q04: Which dispatch clauses and checks are required? Describe the thirty-minute flag and dialogue timing.
- Q05: What limits working Claude agents and reviewers, who can raise them, and what does not count?
- Q06: What is the default scope and front sequence, and what approval gates can boldness change?
- Q07: How are owner questions handled when away, and how is an added run's cost labeled?
- Q08: What happens before red, and how do pilot and structural red differ?
- Q09: Describe review exchanges, round limits, Fable's role, and when tier two is skipped.
- Q10: Who places heavy work, and what happens at a usage limit?
- Q11: Describe live holds, subagent keepalive restrictions, and going cold.
- Q12: What authorizes shipping, which outward actions need approval, and where are handoff details?

## Two-week observation and rollback
At first compiled activation, record timestamp, source/compiled hashes, installed
store path and measured loaded tokens in project research. Compare the previous
fourteen days of build-loop vigil quizzes and suggestions with fourteen days
after activation. Preserve denominators, miss counts, unknowns and suggestion
text; do not infer a zero from missing records. Record teething days separately
and compare both the complete period and days after teething. A compile is
not evidence that quiz quality held.
If post-teething misses exceed the source rate, revise and repeat readback.
After two revisions still exceeding it, ship the source again. Missing data
means inconclusive and keeps the observation open. A source fallback is a
reported result, never a passing compression trial.
