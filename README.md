# mstack

The skills, helper scripts and research I use to work with coding agents.

mstack is the source for my agent skills and global instructions. The skills are written for my own tools, hosts and habits, so adapt them before you use them. The research keeps dated observations and grades every claim from A (a controlled study) to D (opinion); start with a skill you need, or with the *[research index](research/00-index.md)* for the evidence and its limits. The original 2026-11-12 snapshot is the v0.1.0 release. Agents working in this repository should read *[AGENTS.md](AGENTS.md)* instead of this page.

## How I work with agents

People call agent work more art than science. I read that as science nobody has worked out yet, so I keep measuring. Rubisco ([@thedocruby](https://github.com/thedocruby)) put it better:

> Works of art exist as specific examples from a definable probability space which is dependent on the medium! [...] because it's "artistic", it's unfashionable to make a well-defined workspace for stuff like this.

Four ideas run through everything here. **Polymathy**: I read widely, in education technology, psychology, system design, complexity theory, dynamical systems and systems thinking, because the useful idea often comes from another field. **Combinatorial, dialectical understanding**: ideas from those fields get combined and argued against each other until they fit, or one gives way. **Legibility** ([A0](#a0)): make the state of things visible, to agents and to me. **Mastery** ([H2](#habits), [A1.2](#a1), [A5](#a5)): own the code I write and the code agents write for me, and keep seeking it in everything else I do. The reading behind all four is in *[Influences](docs/influences.md)*.

<details><summary><a id="habits"></a><b>Habits under everything</b></summary>

Habits that run through all of my work, inside the build loop and outside it.

<details><summary><b>H1 · The wider habit: transcoding</b></summary>

Every core above takes something costly to read and puts it in a form that is cheap to read. The habit is older than software: [David Eagleman](https://www.eagleman.com/) calls the slice of the world an animal's senses give it its umwelt, and people widen theirs with tools. What a good translation buys is closeness between a cause and its effect, in time, in space and in handling, and each closeness shortens a feedback loop. My working notes, including learning and flow, are in *[research 25](research/25-transcoding.md)*.

Pictures do this best, so this README leans on diagrams and the loop on mock-ups: a state machine or a radar shows in one look what takes paragraphs to say. [paneweft](https://github.com/mikenrafter/paneweft) keeps views of the code inside the code, where they are reused and checked as it changes (*[research 13](research/13-research-direction-views-that-teach.md)*).

</details>

<details><summary><b>H2 · Mastery: from a hunch to a mechanism</b></summary>

Mastery moves one way: from logic that is fuzzy and hard to define, toward well-understood dynamical and mechanical explanations. A legible core is where that explanation ends up. Better models let me build better cores, and better cores make the same models more capable: each turn feeds the next.

My test is a twist on [Richard Feynman](https://www.nobelprize.org/prizes/physics/1965/feynman/biographical/)'s: if I can teach it, I understand it; if I cannot, I have not mastered it. For agents, the student is a weaker model. [James Phoenix](https://github.com/jamesaphoenix) hardens a skill by having a weaker model attempt it and fixing the instructions until it succeeds ([model downgrade testing](https://understandingdata.com/posts/model-downgrade-testing-hardens-agent-skills/)). When it succeeds, the intelligence has moved out of the model and into the skill or the core.

Teaching is needed but not enough: mastery also takes flow with the work, and clarity about it.

</details>

<details><summary><b>H3 · The intelligence floor</b></summary>

Each task has an intelligence floor: [Skill Transfer](https://arxiv.org/abs/2611.18624) finds one skill can lift a strong model and barely help a weak one, yet it only patches text instructions, far too simple for the case below. [Flyxion](https://github.com/standardgalactic) goes further: difficulty is a relation between task and context, and a task gets easy once its combinatorics are compiled into tools, skills or infrastructure nobody questions ([Noun-Free Cognition](https://standardgalactic.github.io/research-projects/Noun-Free%20Cognition.pdf)). Because one abstraction makes the same work harder than another, I treat confusion as a sign of growth and transcoding (*[research 25](research/25-transcoding.md)*) as the way across.

</details>

<details><summary><b>H4 · Friction on purpose: why I run retros</b></summary>

[Geoff Colvin](https://en.wikipedia.org/wiki/Geoff_Colvin)'s [Talent Is Overrated](https://www.penguinrandomhouse.com/books/302153/talent-is-overrated-by-geoff-colvin/) puts expert performance down to deliberate practice: repeated work on one skill, with constant feedback, hard enough that it is not much fun. Most people skip it, which is why doing it pays off. I run **[retros](skills/retro/SKILL.md)** for the same reason: each one turns my recent sessions into feedback I cannot avoid.

So some of my tools add friction on purpose. Good friction makes me learn; bad friction is repetition that teaches nothing ([Building Pi](https://newsletter.pragmaticengineer.com/p/building-pi-and-what-makes-self-modifying)). AI removes both easily, so I try to remove only the bad kind. The review check ([A5.2](#a5)) asks me ten questions about a change before I can call it mine, and the mock-up stage makes me say what I want before anything is built.

</details>

<details><summary><b>H5 · Friction bots: rehearse the hard part</b></summary>

[Mike Kentz](https://mikekentz.substack.com/) builds friction bots for education: chatbots that play a difficult colleague or a struggling student, so people rehearse the hard part and get feedback on it ([Does Practicing on an AI Actually Work?](https://mikekentz.substack.com/p/does-practicing-on-an-ai-actually)). In a counseling study he reviews, practice with feedback improved skills and practice alone did not. In [Make Them Teach It](https://mikekentz.substack.com/p/make-them-teach-it), calculus students teach a bot built to reject jargon and slip back; that is the teaching test from H2 run as a tool. I want my tools to work that way: rehearse the hard part, not skip it.

</details>

</details>

<details><summary><a id="build-loop"></a><b>The build loop: the core workflow, and the quickest way to understand mstack</b></summary>

This is how my agents build a feature, from my first message to a merged pull request (**[build-loop](skills/build-loop/SKILL.md)**). Everything else in mstack, the skills, the tools and the research, serves some part of it, so it is the quickest way into the rest. One orchestrator plans, briefs the other models and brings me only the decisions that are mine. Other models write the tests, the code and the reviews, and programs decide whatever a program can.

A feature goes through up to four stages: a mock-up I approve first, a pilot that tries the idea on a few cases, a structural stage that builds it properly in small slices, and hardening before a release. A0 is the idea underneath; A1 to A8 each open one part with its own diagram, and A9 lists the tools and limits.

<details><summary><a id="a0"></a><b>A0 · Legible cores: the idea under the loop</b></summary>

Everything in the loop rests on one idea: give agents, and me, a solid core that shows where things stand, and keep inference for the edge.

<p align="center"><img src="docs/legible-cores.svg" width="560" alt="Three nested rings: a deterministic core in the middle, judgement around it, the chaos of reality outside"></p>

| Ring | What it does |
|---|---|
| Core: a clock, a ledger, a test, a measurement | Shows the agent, or me, where things stand. Fast and exact. |
| Judgement: the agent, or me | Reads the core and decides. This is where inference earns its cost. |
| Reality: users, hardware, other people | Surprises us, and each surprise feeds back into a better core. |

In the diagrams, the cores sit in the Tools lane: agentpace for time, vigil for waiting, usagewindow for budget, the review log for scores, and Test Quest for whether a test proves anything. Each started as something agents kept guessing at; [A9](#a9) lists them all with their write-ups. When a guess is big enough to build a company on, the **[legible-cores](skills/legible-cores/SKILL.md)** skill has the agent raise it with me as one card.

<details><summary><b>A0.1 · Where the picture comes from</b></summary>

The picture is a twist on the core model of Barry O'Reilly's [residuality theory](https://doi.org/10.1016/j.procs.2020.03.120) (my notes: *[research 18](research/18-girba-wayne-oreilly.md)*), where ordered software sits inside a complex business, which sits inside a disordered world. Here the middle ring is judgement, and the ordered core exists to show that judgement the state of things.

Code alone is fast but cannot adapt. Inference alone adapts but is slow and imprecise. It is also a twist on [Rich Sutton](http://www.incompleteideas.net/)'s [bitter lesson](http://www.incompleteideas.net/IncIdeas/BitterLesson.html): more compute keeps improving the models, but anyone, human or model, who cannot see the state still guesses. So I look for guesses a program could replace.

</details>

<details><summary><b>A0.2 · How to read the diagrams</b></summary>

Each column is one participant, with me on the left, then the models, then the tools. Time runs down. A tinted box is one agent run, and its caption says what that run is given. Tall diamonds are yes/no questions; a box with labelled ports is a question with more than two answers. Green arrows mean yes, red mean no, and dashed blue arrows are notices. A lettered circle continues at the circle with the same letter. The whole loop is the **[build-loop](skills/build-loop/SKILL.md)** skill.

</details>

</details>

<details><summary><a id="a1"></a><b>A1 · Orchestrator: from my request to a planned stage</b></summary>

The orchestrator's job is to keep the work moving without me. I describe what I want; it scopes it, draws a mock-up, and gets an estimate from [agentpace](https://github.com/mikenrafter/agentpace): a likely time and a late-case time, read from how long similar runs really took. I approve the mock-up and the estimate together, and from then on I am free. Questions arrive in my inbox with a default answer, so none of them stops the work.

The orchestrator is Claude Opus unless my Claude budget runs out; then Sol (OpenAI Codex) takes over. Sol is a weak orchestrator today, and making it a better one is work in progress: the **[well-behaved](skills/well-behaved/SKILL.md)** skill and the trait tags in *[quirks.md](skills/build-loop/references/quirks.md)* are where that work shows so far. Neon (Google Gemini, through Antigravity) reads each mock-up for legibility, and its notes and my changes both go into the next version until I approve one.

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a1-dark.svg"><img alt="A1 · Orchestrator: diagram" src="docs/build-loop/a1-light.svg"></picture>

| Skills |
|---|
| **[build-loop](skills/build-loop/SKILL.md)**, [agentpace](https://github.com/mikenrafter/agentpace), **[vigil](skills/vigil/SKILL.md)**, **[question-everything](skills/question-everything/SKILL.md)**, **[workset-walkthrough](skills/workset-walkthrough/SKILL.md)** |
| **Influences** |
| [Herbert Simon](https://en.wikipedia.org/wiki/Herbert_A._Simon) et al. on attention as the scarce resource (*[notes](docs/influences.md)*), and [Cutler](https://github.com/johnpcutler)'s warning that effort proxies mislead, which is why estimates come from measured runs and not from guesses |

<details><summary><b>A1.1 · Why one orchestrator and many workers</b></summary>

The orchestrator holds the plan and my decisions, while each worker starts fresh with a written brief. A worker can't drift from a decision it was never told, and a brief that leaves something out shows up as a wrong result, not as a quiet assumption. While runs are going, vigil keeps the orchestrator's session open and wakes it before its prompt cache expires, and usagewindow says how much of each provider's budget is left.

</details>

<details><summary><b>A1.2 · Question first: an interview before any spec</b></summary>

Before a spec, the agent interviews me on states, edges and precedence, with a recommended answer for each question, so what I picture and what it pictures meet before any code exists (**[question-everything](skills/question-everything/SKILL.md)**). It is one of the habits that keep me able to own code I did not type.

</details>

</details>

<details><summary><a id="a2"></a><b>A2 · Pilot: try the idea on a few cases first</b></summary>

Pilots come first. As I put it to the agents: "launch things as pilots first, because then we're able to gather more data and that data is able to inform implementations that are correct the first time." A pilot covers a few cases, sits behind a switch I can flip on my phone, and is scored only on the three or four areas we agree before it starts. Anything else a reviewer finds goes on a list for hardening.

A pilot skips the slice loop. One run writes all the tests, one run writes all the code, and only the tests the change touches are run. I get a build to try as soon as those pass, and the scored review follows my feedback. Fable, the strongest reviewer (a Claude model), sees every pilot at round 2, even when round 1 passed, because a pilot is where a wrong approach is cheapest to drop.

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a2-1-dark.svg"><img alt="A2 · Pilot: diagram, part 1" src="docs/build-loop/a2-1-light.svg"></picture>

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a2-2-dark.svg"><img alt="A2 · Pilot: diagram, part 2" src="docs/build-loop/a2-2-light.svg"></picture>

| Skills |
|---|
| **[build-loop](skills/build-loop/SKILL.md)** (*[scoping.md](skills/build-loop/references/scoping.md)*), **[test-quality](skills/test-quality/SKILL.md)**, **[question-everything](skills/question-everything/SKILL.md)** |

</details>

<details><summary><a id="a3"></a><b>A3 · Structural slice loop: red and green side by side</b></summary>

Once I say "go wide", the structural stage builds the feature in slices. A slice is 3 to 8 tests, plus 2 to 4 hidden ones, for one small piece of behaviour covering 2 to 5 methods across any modules, or up to 10 inside one module. That band is a trial: each slice records its size and review rounds so the band can be tuned. Red writes a slice's tests and plants small bugs that those tests must catch; green writes the code. Different models do the two jobs, so the code can't simply agree with the tests' blind spots. Red stays up to two slices ahead and spends its waiting time writing tests from the finished code.

Programs referee every handoff. Test Quest (tq) passes red's tests only when each fails for the reason it claims, and tells red which test is broken and how to fix it when one doesn't. It passes green's code only when every planted bug is caught. A screen change is compared with the signed-off mock-up in screenshot pairs. About five minutes into each slice, the orchestrator reads 1 to 5 of the files being worked on, including the current edits, and asks 2 or 3 concrete questions: the direction, a weak input, a missing case, an assumption that looks wrong. Five minutes is early enough that little work is sunk, and late enough that red's tests show where the slice is heading. It never reopens a point a program already settled.

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a3-dark.svg"><img alt="A3 · Structural slice loop: diagram" src="docs/build-loop/a3-light.svg"></picture>

<details><summary><b>A3.1 · Running red and green in parallel</b></summary>

Red and green each keep one thread for the whole feature, because the decisions held in a thread are worth more than the cost of re-reading it. At every cut I ask why more of this can't run in parallel. If the answer is budget, we live with the slower path. If the answer is the code, for example two slices that both need to edit one large file, we split that file first or merge the two edits afterwards, whichever is faster.

</details>

<details><summary><b>A3.2 · Why small slices</b></summary>

[Dan Luu](https://github.com/danluu) found that agents told to use test-driven development wrote more tests but weaker ones, missing the hard cases, and [Yossi Kreinin](https://github.com/yosefk)'s explanation was that tests written before the code know less about what will be hard. So red never runs far ahead: it reads each finished slice before writing the next one, and writes tests from the code while it waits.

Agents also make basic logic mistakes in their own tests: checks that can never fail, expected values copied from the code under test, assertions in branches that never run. So *[Test Quest](docs/tools/testquest.md)* referees every handoff.

| Skills |
|---|
| **[build-loop](skills/build-loop/SKILL.md)** (*[slices.md](skills/build-loop/references/slices.md)*), **[test-quality](skills/test-quality/SKILL.md)**, **[ratchets](skills/ratchets/SKILL.md)** |
| **Influences** |
| Dan Luu (above; agents also name testing techniques and then mostly test the ordinary way), and [Sul](https://github.com/stuartsul) and [Ré](https://cs.stanford.edu/people/chrismre/), for whom trust moves to the spec |

</details>

<details><summary><b>A3.3 · Tests from the code, in two waves</b></summary>

Tests from the code (white-box tests) come in two waves. While red waits for green, it reads the slices green has finished and adds tests where the code is not obviously correct, in their own commits so they never block green. When green is mostly done, red reads the whole implementation, adjusts tests at the real edges and plants bugs in the parts that are not obviously correct. Each adjusted test has to pass a revert check: red when the code is broken, green when it is restored. This work happens in a scratch copy of the checkout, so it can't damage the live tree.

</details>

<details><summary><b>A3.4 · Tests as fields (work in progress)</b></summary>

Underneath sits an idea I'm still working out: tests as a description of how a system responds when its conditions change, not of one state at one moment (*[tests as fields, work in progress](research/24-tests-as-fields.md)*). The `# reaches:` notes (which prove a conditional test's trigger actually runs) and the hidden tests are the first small pieces of it.

</details>

</details>

<details><summary><a id="a4"></a><b>A4 · Review ladder: five capped rounds against moving bars</b></summary>

Review is where most of the cost goes, so it has hard limits. Every round is reviewed by a model that wrote none of the code. It scores each agreed area from 1 to 10, and the review log, a program, checks each score against the bar for this stage. The orchestrator challenges at least one finding before any fix is spent on it, and twice with Fable. Findings that survive go to a fresh fixer.

The ladder caps the rounds. Rounds 1 and 2 rotate between model makers, and a pass there gets a second opinion from a fresh Opus. Round 3 is Fable's and decides whether to ship. If round 3 still falls short, more fixes are the wrong answer: Fable is asked what to change, I decide whether the scope changes, the new approach is built, and rounds 4 and 5 review it. After round 5 the decision is mine.

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a4-dark.svg"><img alt="A4 · Review ladder: diagram" src="docs/build-loop/a4-light.svg"></picture>

| Skills |
|---|
| **[build-loop](skills/build-loop/SKILL.md)** (*[review.md](skills/build-loop/references/review.md)*, *[review-v2.md](skills/build-loop/references/review-v2.md)*, *[bars.md](skills/build-loop/references/bars.md)*), **[technical-excellence](skills/technical-excellence/SKILL.md)** |
| **Influences** |
| [John Coleman](https://www.fire.org/about-us/our-team/john-coleman) on assigned stances in deliberation (*[notes](docs/influences.md)*), Anthropic's ["many independent catches"](https://alignment.anthropic.com/2025/bumpers/), and [Pennarun](https://github.com/apenwarr)'s point that a review comment which keeps coming back should become a check |

<details><summary><b>A4.1 · Bars that move with the stage</b></summary>

One of my tools spent eight review rounds on concurrency races no real user would hit, while it was still a prototype. So each area (legibility, architecture, testability, durability, error paths, concurrency, performance, security) gets its own bar, a score from 6 to 10 that the review must reach, and the bars change with the stage. "Full bars" means the structural or hardening bars below, as opposed to a pilot's few agreed ones.

![Review bars by stage for an example feature](docs/review-bars.svg)

A pilot is scored only on the three or four areas I agree to up front (the others sit at the floor of 6 in the chart above). The structural stage peaks on architecture, because it gets expensive to change after that. Hardening raises concurrency, durability and performance. The chart is an example feature that writes the user's data.

</details>

<details><summary><b>A4.2 · Bars by stage</b></summary>

The bars for the example feature in the A4.1 chart, which writes the user's data:

| Concern | Pilot | Structural | Hardening |
|---|---|---|---|
| Legibility | 8 | 8 | 7 |
| Architecture | 7 | 10 | 8 |
| Testability | 6 | 8 | 8 |
| Durability | 9 | 8 | 9 |
| Error paths | 7 | 8 | 8 |
| Concurrency | 6 | 8 | 9 |
| Performance | 6 | 7 | 8 |
| Security | 6 | 9 | 9 |

</details>

<details><summary><b>A4.3 · Security and the threat model</b></summary>

Security is judged against a written threat model for each project: who can reach it, what strangers can feed it, and what it holds. A finding needs a realistic case under that model to block a round; two agents sending the same request in the same millisecond goes on the hardening list. The threat model is one piece of a larger idea, Barry O'Reilly's residuality theory: put the system under plausible stresses, record the states it falls into and the small changes that let it survive them. My [residual](https://github.com/mikenrafter/residual) tool keeps that as project data the agents can check. It will get its own diagrams.

</details>

</details>

<details><summary><a id="a5"></a><b>A5 · Hardening: full bars, then the review bots</b></summary>

Hardening happens once, just before an upstream pull request or a release. It takes everything held back from earlier reviews, plus open entries from audits, and works through them at the full bars ([A4](#a4)). This is when the thorough tests are written: every item, pixels and frames, edge cases. Until now we tested the design rather than the symptoms, because symptom tests written early break with every design change.

After the pull request opens, review bots comment on each push. Their own labels don't track how much a finding matters, so each one is sorted by its real weight. Real bugs get fixed in every place they occur, with a test that fails without the fix. Everything else gets a one-line reply. All fixes for one bot pass go in one push, since every push starts another pass, and after three passes only real bugs are fixed.

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a5-1-dark.svg"><img alt="A5 · Hardening: diagram, part 1" src="docs/build-loop/a5-1-light.svg"></picture>

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a5-2-dark.svg"><img alt="A5 · Hardening: diagram, part 2" src="docs/build-loop/a5-2-light.svg"></picture>

| Skills |
|---|
| **[build-loop](skills/build-loop/SKILL.md)** (*[bots.md](skills/build-loop/references/bots.md)*), **[pr-stacks](skills/pr-stacks/SKILL.md)**, **[publishing-scrub](skills/publishing-scrub/SKILL.md)**, **[adaptive-hardening](skills/adaptive-hardening/SKILL.md)** |

<details><summary><b>A5.1 · Pull requests written to be reviewed</b></summary>

The pull request itself is written to be reviewed. Large changes go out as a stack of pull requests under a size limit, with a ten-question check ([A5.2](#a5)) and a journey record ([A5.3](#a5)). A review tool that makes diffs easier to read is in the works and not public yet.

</details>

<details><summary><b>A5.2 · Review check: ten questions I must answer</b></summary>

Every pull request ends with ten questions about the change. If I answer 24 of 30 points correctly, I have reviewed it; if not, I read again before it merges (**[pr-stacks](skills/pr-stacks/SKILL.md)**). Agents write most of the code, and this is how I stay able to explain and change it.

</details>

<details><summary><b>A5.3 · Journey file: the paths I dropped explain the one I took</b></summary>

Each feature keeps its mock-up versions, pilots, my decisions and its dead ends, and every pull request body tells that story. Months later, the reason for a choice is still there to read.

</details>

</details>

<details><summary><a id="a6"></a><b>A6 · Nitpick vault: what gets fixed now and what waits</b></summary>

Not every finding deserves a fix now. A finding blocks the round only if it is needed to pass and comes with a realistic case under the threat model. A small fix found while a bigger issue is open is held until that issue closes. A finding with no real-world case waits for hardening. A problem this change didn't cause goes on a follow-up list. Reviewers never see the held lists, so they can't keep raising the same items.

After Fable's round (or a later one) passes, Fable picks at most two of the held small fixes worth making; the rest are closed with the reason recorded. Audits and retros also find problems outside any review. Those go to an audit list, one entry each, and are never fixed in passing: a fix nobody reviews is how new bugs get in.

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a6-dark.svg"><img alt="A6 · Nitpick vault: diagram" src="docs/build-loop/a6-light.svg"></picture>

| Skills |
|---|
| **[build-loop](skills/build-loop/SKILL.md)** (*[review.md](skills/build-loop/references/review.md)*, *[nitpicks.md](skills/build-loop/references/nitpicks.md)*), **[comment-audit](skills/comment-audit/SKILL.md)**, **[retro](skills/retro/SKILL.md)** |
| **Influences** |
| [Matheus Lima](https://github.com/matheusml), on documenting the complexity you avoided (*[notes](docs/influences.md)*) |

</details>

<details><summary><a id="a7"></a><b>A7 · Hidden tests: tests the builder never sees</b></summary>

Hidden tests catch code written to pass the tests instead of to do the job. For each slice, red writes two sets from the same agreed behaviour: normal tests the builder sees, then hidden tests it never sees. The hidden set is encrypted, but not as a security boundary. The encryption is there so that no agent reads the tests by accident while searching the project.

When a hidden test fails, the builder is told which behaviour failed, never the test itself. After two failed tries the orchestrator steps in. It can give guidance, or move the failing hidden tests into the normal suite so the builder can see them. For areas whose required score is 9 or more it can only give guidance, and if that isn't enough the slice waits. At review, every hidden test becomes a normal test in the slice's commit, and the sealed file stays as the record of what was held back.

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a7-dark.svg"><img alt="A7 · Hidden tests: diagram" src="docs/build-loop/a7-light.svg"></picture>

| Skills |
|---|
| **[build-loop](skills/build-loop/SKILL.md)** (*[holdouts.md](skills/build-loop/references/holdouts.md)*), **[test-quality](skills/test-quality/SKILL.md)** |

</details>

<details><summary><a id="a8"></a><b>A8 · Choosing a model: who builds, who reviews, and why they alternate</b></summary>

Each model has its own strengths, its own budget window and its own prompt-cache lifetime, so the choice follows rules instead of habit. A builder first reuses its last thread if that thread has room and a warm cache. Otherwise a Claude model builds if Claude's budget allows: Sonnet runs through Antigravity first, which bills a separate Claude pool, and Opus stays on the Claude plan. Sol writes the tests by default.

A model plus the interventions in its brief is one identity, a bundle, and it behaves differently from the bare model. Wherever two seats must be kept apart, such as red and green or a reviewer and the code's author, the bundles must differ. The models usually differ too, but the same model may fill both seats when that saves budget. Fable's seats and the hardening pass's last fresh-Opus review are named for those models.

Neon reads each mock-up for legibility and sits out general review rounds. That is a budget choice, since its pool is the smallest, not a judgement of its reviews.

The quirks behind these rules, such as Sol running on after its verdict or Neon's short cache, are recorded with evidence in *[quirks.md](skills/build-loop/references/quirks.md)*.

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a8-dark.svg"><img alt="A8 · Choosing a model: diagram" src="docs/build-loop/a8-light.svg"></picture>

| Skills |
|---|
| **[build-loop](skills/build-loop/SKILL.md)** (*[roles.md](skills/build-loop/references/roles.md)*, *[slots.md](skills/build-loop/references/slots.md)*, *[providers.md](skills/build-loop/references/providers.md)*, *[budget.md](skills/build-loop/references/budget.md)*) |

<details><summary><b>A8.1 · Why alternate models</b></summary>

Each model has its own blind spots, and a mistake one model makes is often one another model would catch. Switching model maker between rounds keeps one maker's blind spot from passing twice. It also spreads the work across providers' budget windows, so one running low slows the loop instead of stopping it.

</details>

</details>

<details><summary><a id="a9"></a><b>A9 · Tools and limits: budgets, cache windows and referees</b></summary>

The limits that shape the rules in A8, and the tools that act as the programs in the earlier diagrams. Cache windows matter because a session that waits past its cache pays to re-read everything; vigil's wake-up times are set just inside each one.

Each linked tool has a short write-up (drafts for now). The models' budgets, cache windows and context limits are in *[models.md](docs/models.md)*.

<details><summary><b>A9.1 · Legible cores</b></summary>

| Tool | What it gives | Used in |
|---|---|---|
| *[vigil](docs/tools/vigil.md)* | one hold item per run; keepalive wakes the orchestrator before its cache lapses; slice-done notices; overdue alarm at the run's P80 | A1, A3 |
| *[usagewindow](docs/tools/usagewindow.md)* | % left per provider window, and when each resets | A1, A8 |
| *[agentpace](docs/tools/agentpace.md)* | a likely time and a late-case time for the deliverable; the late case per run sets vigil's overdue alarm | A1 |
| *[review-ledger](docs/tools/review-ledger.md)* | rounds, scores, challenges and held lists; says what comes next: another round, the stability check, picking small fixes, a step back, or stuck | A2, A4, A6 |
| *[Test Quest (tq)](docs/tools/testquest.md)* | tests fail for the right reason; every planted bug is caught; a test fails when its code is broken; names a broken test and how to fix it | A3 |
| Layout-shift score | the browser's layout-shift score (CLS), instead of judging stability by eye | A3 |

</details>

<details><summary><b>A9.2 · Grey areas: a program plus judgement</b></summary>

Each of these leans on a model or on me for part of its answer, so it is not a core yet.

| Tool | What it gives | Used in |
|---|---|---|
| A separate judge | a model that wrote none of the Test Quest rules grades their findings | A3 |
| *[Look check](docs/tools/look-check.md)* | screenshot pairs against the signed-off mock-up | A3 |
| [residual](https://github.com/mikenrafter/residual) | records the states a system falls into under stress, and what lets it survive them | A4 |
| [paneweft](https://github.com/mikenrafter/paneweft) | views of the code that live inside it, for me and for agents | outside the loop |

</details>

<details><summary><b>A9.3 · Other tools</b></summary>

| Tool | What it gives | Used in |
|---|---|---|
| *[holdout](docs/tools/holdout.md)* | seals and unseals hidden tests | A7 |
| *[Boat](docs/tools/boat.md)* | cloud Linux sandboxes for heavy builds and full test runs | A3, A5 |
| *[vidin](docs/tools/vidin.md)* | reads a screen recording as timestamped keyframes | A5 |

</details>

</details>

</details>

### Model quirks

*[Model quirks](docs/model-quirks.md)* lists each model's habits that cost time or quality, what we do about each, and the evidence.

### What I measure, and what I watch others notice

Two budgets bound this work. Money is tokens, counted against each provider's usage windows by [usagewindow](https://github.com/mikenrafter/usagewindow), plus cloud sandbox hours. Attention is the turns and minutes a feature takes from me. Quality is what judged samples and scored review rounds report. Two regular runs turn both sides into something I can read.

A **[retro](skills/retro/SKILL.md)** reads my recent agent sessions and review ledgers, and estimates what each decision cost. The first one covered ten days and about a dozen projects, and its costliest finding was my own habit: adding acceptance criteria after a build had started. Why I put myself through it is in [H4](#habits). The **[practice watch](skills/practice-watch/SKILL.md)** runs every Friday. It collects what the engineers I learn from have published, compares it with these skills, and says what, if anything, I should change.

<details><summary><b>What I have measured so far</b></summary>

Small samples from my own work, not controlled studies.

| Question | How I measure it | What it showed |
|---|---|---|
| Where do the tokens go? | 504 of my transcripts, 50,563 API calls (*[research 06](research/06-usage-claude.md)*) | Keepalive ticks drove about a quarter of estimated Claude cost, and subagents half. So vigil replaced the ticks, and one working Claude agent runs at a time. |
| Does another review round pay? | 39 labeled later rounds across six projects (*[review-budget report](research/elo-code-health/review-budget/REPORT.md)*) | No rating model beat a simple baseline at predicting whether one more round finds something, so rounds stop on scores against the bars, not on a formula. |
| Which model for which job? | Head-to-head runs on the same brief, logged per model | On one port, Gemini 4 Hydrogen and Claude Sonnet kept every real finding; Hydrogen was faster and wrote twice the code. Cheaper models implement, and Opus judges samples. |
| How long will this take? | [agentpace](https://github.com/mikenrafter/agentpace) estimates against actual run times | In 2026-11-20 to 2026-11-27, only 8 of 373 runs had an estimate, and all 8 were 4 to 25 times too high. Still open. |
| What costs my attention? | The first ten-day retro, about a dozen projects; costs estimated from elapsed time and my turns | Acceptance criteria I added after a build had started, in every project; one feature took 6 design turns, about 81 minutes. Next: my setup not checked first; a phone permission I had denied took 103 minutes to trace. |

</details>

<details><summary><b>What changed my mind lately</b></summary>

Some came from my own measurements, and some from the practice watch, where someone else noticed it first.

| Finding | Where it lives now |
|---|---|
| A broken run can come out as a good score: a failed build counts every mutant as killed ([Robert C. Martin's mutator](https://github.com/unclebob/mutator/pull/39)), a dropped exit status reads as a pass ([Matt Pocock](https://github.com/mattpocock/skills/pull/1479)) | test-quality failure mode 14 |
| A check that cannot run must fail, and every gate gets watched failing once before it is trusted | **[ratchets](skills/ratchets/SKILL.md)** |
| A rule's precision differs a lot by language, so each rule blocks or only warns per language, decided by a vote of repos with enough judged findings | *[testquest](docs/tools/testquest.md)* gates, being measured |
| Reading a new rule back to three fresh agents finds wording they would misread ([Matt Pocock](https://github.com/mattpocock/skills/pull/1474)) | a pilot over ten skill edits |
| A row of substring checks over one text hides drift; one golden of the whole text does not | test-quality failure mode 13 |

</details>

<details><summary><b>Who the practice watch follows</b></summary>

| Person | Why I follow them |
|---|---|
| [John Ousterhout](https://github.com/johnousterhout) | A Philosophy of Software Design: deep modules, comments as interface design |
| [Kent Beck](https://github.com/KentBeck) | Tidy First?: structure and behaviour changes kept apart; augmented coding |
| [Matt Pocock](https://github.com/mattpocock) | His agent skills: grilling, glossary, decision records, retros, labelled pull requests |
| [Lauren Tan (poteto)](https://github.com/poteto) | Verification skills and a decision trail for agents at Cursor |
| [Robert C. Martin](https://github.com/unclebob) | Quality gates for agents: mutation testing, CRAP scores |
| [Theo Browne](https://github.com/t3dotgg) | His agent stack and steady commentary on AI tooling |
| [Dex Horthy](https://github.com/dexhorthy) | Context engineering; research, plan, implement |
| [Armin Ronacher](https://github.com/mitsuhiko) | Essays and experiments on agentic coding; Rust and Python tooling |
| Barry M. O'Reilly | Residuality theory: stressors, attractors, residues |
| [Tudor Gîrba](https://github.com/girba) | Moldable development and Glamorous Toolkit |
| [Hillel Wayne](https://github.com/hwayne) | Formal methods and specification |

The list, with the feeds polled for each person, is [sources.toml](research/practice-watch/sources.toml). Digests: *[2026-11-27](research/practice-watch/2026-11-27.md)*, *[2026-11-20](research/practice-watch/2026-11-20.md)*.

</details>


### Testing practices against what really happened

<details><summary><b>Replaying real bugs against a practice</b></summary>

I want to test practices against things that happened. The plan is to take real bugs, reverts and decisions I later undid in my own repositories, hide how each one ended, and see whether a given prompt, skill or piece of advice from a well-known practitioner leads an agent to the good outcome. *[testquest](docs/tools/testquest.md)* is the first small step.

</details>

## Skills

Clone the repository and ask your agent to read the `SKILL.md` you need and the files it points to:

```sh
git clone https://github.com/mikenrafter/mstack.git
```

Skills are grouped into sets that run together:

| If you want to | Use these together |
|---|---|
| Build a feature with agents, from first question to merged code | **[question-everything](skills/question-everything/SKILL.md)**, **[build-loop](skills/build-loop/SKILL.md)**, **[test-quality](skills/test-quality/SKILL.md)** |
| Stop agents guessing, and learn from each week | **[legible-cores](skills/legible-cores/SKILL.md)**, **[retro](skills/retro/SKILL.md)**, **[practice-watch](skills/practice-watch/SKILL.md)** |
| Review a design and ship it in small pieces | **[technical-excellence](skills/technical-excellence/SKILL.md)**, **[deliberate-changes](skills/deliberate-changes/SKILL.md)**, **[pr-stacks](skills/pr-stacks/SKILL.md)** |
| Make a lesson stick so it never comes back | **[ratchets](skills/ratchets/SKILL.md)**, **[adaptive-hardening](skills/adaptive-hardening/SKILL.md)**, **[comment-audit](skills/comment-audit/SKILL.md)** |
| Write for people | **[plain-writing](skills/plain-writing/SKILL.md)**, **[unslop](skills/unslop/SKILL.md)**, **[writing-copy](skills/writing-copy/SKILL.md)** |
| Publish without leaking or overstepping | **[readme](skills/readme/SKILL.md)**, **[publishing-scrub](skills/publishing-scrub/SKILL.md)**, **[no-unsolicited-upstream](skills/no-unsolicited-upstream/SKILL.md)** |
| Wait for long work without burning budget | **[vigil](skills/vigil/SKILL.md)**, **[uw-agent](skills/uw-agent/SKILL.md)**, **[manual-keepalive](skills/manual-keepalive/SKILL.md)** |
| Run builds on my hosts | **[boat](skills/boat/SKILL.md)**, **[low-ram-hosts](skills/low-ram-hosts/SKILL.md)**, **[capable-hosts](skills/capable-hosts/SKILL.md)**, **[iterating-with-nix](skills/iterating-with-nix/SKILL.md)** |

<details><summary><b>The other skills, and how to install one</b></summary>

The rest are single tools for my setup: **[scout-module-locks](skills/scout-module-locks/SKILL.md)**, **[tea](skills/tea/SKILL.md)**, **[tailcook](skills/tailcook/SKILL.md)**, **[github-stars](skills/github-stars/SKILL.md)**, **[cyber-build-loop](skills/cyber-build-loop/SKILL.md)** (clean-room reverse engineering, built from the build-loop insights that apply to it) **[handling-ambiguous-work](skills/handling-ambiguous-work/SKILL.md)** (recovering a thread after a provider error), **[well-behaved](skills/well-behaved/SKILL.md)** (my workflows applied in Codex) and **[workset-walkthrough](skills/workset-walkthrough/SKILL.md)** (walking a large request item by item through the question tool, so differences in how the work is pictured surface early).

Copy a whole skill directory when you install one; `build-loop` needs its `references/` and `scripts/`, and the companion skills a skill names must be installed too. Installation paths and tool names vary by agent. The host and tool skills describe my environment, and reading them does not install those tools.

</details>

## Limits

The research covers one person on one host. Nothing in it measures escaped defects, production impact or what I learned. The *[Test Quest (tq)](docs/tools/testquest.md)* precision numbers come from a model judging samples of findings, not from people. Several habits above are pilots, and their status says so.

## Research

*[research/00-index.md](research/00-index.md)* starts the literature review and the analysis of my own agent usage.

<details><summary><b>What else is there</b></summary>

Raw transcripts and private usage data are left out; citations to them are marked as private. *[RELEASE.md](RELEASE.md)* lists publication checks and open questions, *[research/PLAN.md](research/PLAN.md)* the dated plan, and *[related.md](related.md)* the neighboring tools. `research/site/index.html` is an optional reader for sections 00 to 09; it fetches the Markdown files and outside rendering libraries, so it needs HTTP hosting. The Markdown files are the main way to read it.

</details>

## Influences

Much of how I build comes from what I read, and most of it carries no engineering label. *[docs/influences.md](docs/influences.md)* collects the sources from my Readwise library that shaped this work most, in three groups: systems that persist (residuality, deep modules, systems thinking, legibility), learning and mastery (deliberate practice, memory, flow, reading widely), and people and agents (interfaces, alarms, assistants, trust). Each section opens with diagrams of how the ideas fit; each source is one line that opens to why it matters, my notes on it and passages I highlighted. Every source is linked, and the originals are worth reading in full.


## For agents and contributors

*[AGENTS.md](AGENTS.md)* covers editing and installing skills, the helper scripts and their tests, and the rules for publishing.

## License

[MIT](LICENSE), copyright 2026 Tyler Slaughter. The license covers original material in this repository. Cited publications and third-party material keep their own rights.
