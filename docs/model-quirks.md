# Model quirks

Each model I work with has habits that cost time or quality unless something handles them. A habit becomes an entry here once I have seen it twice, or once with a written report from someone I follow. It leaves when two trials in a row no longer show it. Every entry says what the model does, what we do about it (a line in every brief to that model, a check, or a different model for the job), and where we saw it.

## Three kinds of sycophancy

- **Orchestrator → owner (worst):** agrees with the owner's approach without testing its trade-offs. Briefs require an independent judgment before agreement.
- **Reviewer → author:** softens findings or awards scores without evidence. Findings and scores must cite the behavior checked.
- **Implementer → reviewer:** treats every suggestion as an instruction, even when it does not meet the concern bar. Judge each finding before changing code; record justified refusals.

Test: a review handoff distinguishes accepted findings from justified refusals; agreement and scores cite evidence.

## Sol (OpenAI Codex)

Builder and test writer by default; one of three rotating reviewers.

<details><summary><b>Keeps running after its verdict</b></summary>

**What happens.** As a reviewer it writes its verdict, then keeps working for hours, while the orchestrator waits on a run that is already finished.

**What we do.** Every review brief ends with "stop right after your verdict". When a review runs long, the orchestrator reads it once, takes the verdict if it is there, and cancels the run.

**Seen.** Reported by other practitioners (waits of 9 to 10 hours, five times in one night); being measured here.

</details>

<details><summary><b>Runs heavy builds wherever it stands</b></summary>

**What happens.** It started full toolchain builds on my small local machine and filled its disk.

**What we do.** Briefs name the build machine (a remote sandbox) and the rule to keep 1 GB free locally.

**Seen.** Seen here, 2026-11-19.

</details>

<details><summary><b>Can't judge whether a screen works</b></summary>

**What happens.** It can't tell whether a screen serves its purpose.

**What we do.** It never judges a mock-up or checks a build against one; a different model does.

**Seen.** My own observation, 2026-11-28.

</details>

<details><summary><b>Drops details from a signed-off mock-up</b></summary>

**What happens.** Elements, states and interactions from the approved mock-up go missing in its build.

**What we do.** Before coding it lists every element, state and interaction, then checks each off or says why it dropped it. The orchestrator compares screenshot pairs.

**Seen.** My own observation, 2026-12-01.

</details>

<details><summary><b>Ignores a format or look it was given</b></summary>

**What happens.** Given a written format or an approved reference, it makes its own version instead. A pull request description ignored my format; a UI kit rebuilt colours from scratch, and its tests passed anyway because they checked behaviour only.

**What we do.** It gets no format-bound writing. Anything visual it builds gets a test that compares computed styles with the reference, and the orchestrator compares one pair by eye.

**Seen.** Two cases in one night, 2026-12-02.

</details>

<details><summary><b>Rewrites what already exists</b></summary>

**What happens.** It writes new code where existing code already does the job.

**What we do.** Briefs ask it to name the existing code, or say in one line why it can't be reused.

**Seen.** My own observation and an audit, 2026-11-30 to 12-01.

</details>

<details><summary><b>Builds a different UI change than asked</b></summary>

**What happens.** It misreads UI requests.

**What we do.** It restates the change (what moves, what changes, what stays) and gets confirmation before building.

**Seen.** My own observation, 2026-12-01.

</details>

<details><summary><b>Hard to talk to directly</b></summary>

**What happens.** Dense, jargon-heavy replies; runs ahead on its own reading of the task; forgets earlier decisions; lists options without picking one.

**What we do.** Briefs ask for plain sentences in my terms, a one-line statement of its interpretation, a reread of decisions before replying, and a recommendation first.

**Seen.** My own observation, 2026-12-01.

</details>

## Neon (Google Gemini, via Antigravity)

Reviewer in rounds 1 to 2 and 4 to 5; reads mock-ups for legibility.

<details><summary><b>Ends its turn while work is still running</b></summary>

**What happens.** It stopped while a data fetch was still going and only resumed when prompted.

**What we do.** Briefs say never to end a turn with work in flight; a finish without the deliverable gets one "continue".

**Seen.** Reported by others; not seen in three runs that carried the brief line.

</details>

<details><summary><b>Claims work is done before measuring it</b></summary>

**What happens.** It reported performance work as done before any profiling ran.

**What we do.** Every performance or completion claim must name its measurement; the orchestrator asks for it before passing the claim on.

**Seen.** Seen here, 2026-11-21.

</details>

<details><summary><b>Its prompt cache lasts about 4 to 5 minutes</b></summary>

**What happens.** After a pause of 5 minutes or more it re-reads its whole conversation at full price. One thread reached 504k of a 512k context.

**What we do.** A fresh Neon session past about 100k of context, briefed from files; no idle waits over about 4 minutes inside a run.

**Seen.** Measured here, 2026-11-21: cached after 1 to 4 minutes idle, uncached after 5, 10 and 20.

</details>

<details><summary><b>Answers check-ins in its final report</b></summary>

**What happens.** Questions sent mid-run were answered only at the end.

**What we do.** Briefs ask it to answer check-ins in chat, then continue.

**Seen.** One of two runs, 2026-11-21.

</details>

<details><summary><b>Misses a skill named in passing</b></summary>

**What happens.** It didn't load a skill mentioned inside a longer sentence.

**What we do.** Each skill gets its own line with an instruction to load it.

**Seen.** Reported by others.

</details>

<details><summary><b>Analysis is less reliable than its code</b></summary>

**What happens.** 10 of 72 claims about architecture were wrong, while its code changes checked out.

**What we do.** Its analysis is unverified until checked; a blocking finding from it needs a reproduction, a failing test or a line the orchestrator has read.

**Seen.** Reported by others.

</details>

<details><summary><b>Implements every reviewer suggestion</b></summary>

**What happens.** Neon follows another model's suggestions too readily, implementing changes even when the issue does not warrant them (implementer → reviewer sycophancy).

**What we do.** Its brief requires an independent judgment against the concern bar for every finding, with a reason for accepting or refusing it.

**Seen.** Theo Browne, [The Last Model Tier List of 2026](https://www.youtube.com/watch?v=B8VvqTBBnYE), 2026-12-16; practitioner report, not a local measurement.

Test: a Neon fix report gives a bar-based acceptance or refusal for each finding before implementing it.

</details>

## Sonnet (Anthropic Claude), as a worker

Builder and fixer when the Claude worker slot is free.

<details><summary><b>Polls a remote job with sleep</b></summary>

**What happens.** It waited on a remote build with sleep-and-check loops.

**What we do.** Briefs say to attach to the job or check it by ID; the harness also blocks the sleep.

**Seen.** Three sessions, 2026-11-25 to 26.

</details>

The working version, with detection rules and trait tags, is *[quirks.md](../skills/build-loop/references/quirks.md)*.
