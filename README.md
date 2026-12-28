# mstack

The skills, helper scripts and research I use to work with coding agents.

mstack is the source for my agent skills and global instructions. The skills are written for my own tools, hosts and habits, so adapt them before you use them. The research keeps dated observations and grades every claim from A (a controlled study) to D (opinion); start with a skill you need, or with the *[research index](research/00-index.md)* for the evidence and its limits. The original 2026-11-12 snapshot is the v0.1.0 release. Agents working in this repository should read *[AGENTS.md](AGENTS.md)* instead of this page.

Portable code checks live in [checkset](https://github.com/mikenrafter/checkset). Install
checkset on PATH for size, line, density, structure, phase and naming checks. The existing
mstack script paths forward to it for one compatibility release.

Find executables, installation routes, platform limits and health checks in the [tool inventory](docs/tools.md).

## How I work with agents

People call agent work more art than science. I read that as science nobody has worked out yet, so I keep measuring. Rubisco ([@thedocruby](https://github.com/thedocruby)) put it better:

> Works of art exist as specific examples from a definable probability space which is dependent on the medium! [...] because it's "artistic", it's unfashionable to make a well-defined workspace for stuff like this.

Four ideas run through everything here. **Polymathy**: I read widely, in education technology, psychology, system design, complexity theory, dynamical systems and systems thinking, because the useful idea often comes from another field. **Combinatorial, dialectical understanding**: ideas from those fields get combined and argued against each other until they fit, or one gives way. **Legibility** ([Ethos](#ethos)): make the state of things visible, to agents and to me. **Mastery** ([Mastery](#mastery-from-a-hunch-to-a-mechanism), [A1.2](#a1), [A6](#a6)): own the code I write and the code agents write for me, and keep seeking it in everything else I do. The reading behind all four is in *[Influences](docs/influences.md)*.

<details><summary><h2 id="ethos">Ethos: the ideas under the loop</h2></summary>

Everything in the loop rests on one idea: give agents, and me, a solid core that shows where things stand, and keep inference for the edge.

<p align="center"><img src="docs/legible-cores.svg" width="560" alt="Three nested rings: a deterministic core in the middle, judgement around it, the chaos of reality outside"></p>

| Ring | What it does |
|---|---|
| Core: a clock, a ledger, a test, a measurement | Shows the agent, or me, where things stand. Fast and exact. |
| Judgement: the agent, or me | Reads the core and decides. This is where inference earns its cost. |
| Reality: users, hardware, other people | Surprises us, and each surprise feeds back into a better core. |

In the diagrams, the cores sit in the Tools lane: agentpace for time, vigil for waiting and budget, the review log for scores, and Test Quest for whether a test proves anything. Each started as something agents kept guessing at; [Tools](docs/tools.md) lists them all with their write-ups. When a guess is big enough to build a company on, the **[legible-cores](skills/legible-cores/SKILL.md)** skill has the agent raise it with me as one card.

#### Where the picture comes from

The picture is a twist on the core model of Barry O'Reilly's [residuality theory](https://doi.org/10.1016/j.procs.2020.03.120) (my notes: *[research 18](research/18-girba-wayne-oreilly.md)*), where ordered software sits inside a complex business, which sits inside a disordered world. Here the middle ring is judgement, and the ordered core exists to show that judgement the state of things.

Code alone is fast but cannot adapt. Inference alone adapts but is slow and imprecise. It is also a twist on [Rich Sutton](http://www.incompleteideas.net/)'s [bitter lesson](http://www.incompleteideas.net/IncIdeas/BitterLesson.html): more compute keeps improving the models, but anyone, human or model, who cannot see the state still guesses. So I look for guesses a program could replace.



#### The wider habit: transcoding

Every core above takes something costly to read and puts it in a form that is cheap to read. The habit is older than software: [David Eagleman](https://www.eagleman.com/) calls the slice of the world an animal's senses give it its umwelt, and people widen theirs with tools. What a good translation buys is closeness between a cause and its effect, in time, in space and in handling, and each closeness shortens a feedback loop. My working notes, including learning and flow, are in *[research 25](research/25-transcoding.md)*.

Pictures do this best, so this README leans on diagrams and the loop on mock-ups: a state machine or a radar shows in one look what takes paragraphs to say. [paneweft](https://github.com/mikenrafter/paneweft) keeps views of the code inside the code, where they are reused and checked as it changes (*[research 13](research/13-research-direction-views-that-teach.md)*).



#### Mastery: from a hunch to a mechanism

Mastery moves one way: from logic that is fuzzy and hard to define, toward well-understood dynamical and mechanical explanations. A legible core is where that explanation ends up. Better models let me build better cores, and better cores make the same models more capable: each turn feeds the next.

My test is a twist on [Richard Feynman](https://www.nobelprize.org/prizes/physics/1965/feynman/biographical/)'s: if I can teach it, I understand it; if I cannot, I have not mastered it. For agents, the student is a weaker model. [James Phoenix](https://github.com/jamesaphoenix) hardens a skill by having a weaker model attempt it and fixing the instructions until it succeeds ([model downgrade testing](https://understandingdata.com/posts/model-downgrade-testing-hardens-agent-skills/)). When it succeeds, the intelligence has moved out of the model and into the skill or the core.

Teaching is needed but not enough: mastery also takes flow with the work, and clarity about it.



#### The intelligence floor

Each task has an intelligence floor: [Skill Transfer](https://arxiv.org/abs/2611.18624) finds one skill can lift a strong model and barely help a weak one, yet it only patches text instructions, far too simple for the case below. [Flyxion](https://github.com/standardgalactic) goes further: difficulty is a relation between task and context, and a task gets easy once its combinatorics are compiled into tools, skills or infrastructure nobody questions ([Noun-Free Cognition](https://standardgalactic.github.io/research-projects/Noun-Free%20Cognition.pdf)). Because one abstraction makes the same work harder than another, I treat confusion as a sign of growth and transcoding (*[research 25](research/25-transcoding.md)*) as the way across.



#### Friction on purpose: retros and friction bots

[Geoff Colvin](https://en.wikipedia.org/wiki/Geoff_Colvin)'s [Talent Is Overrated](https://www.penguinrandomhouse.com/books/302153/talent-is-overrated-by-geoff-colvin/) puts expert performance down to deliberate practice: repeated work on one skill, with constant feedback, hard enough that it is not much fun. Most people skip it, which is why doing it pays off. I run **[retros](skills/retro/SKILL.md)** for the same reason: each one turns my recent sessions into feedback I cannot avoid.

So some of my tools add friction on purpose. Good friction makes me learn; bad friction is repetition that teaches nothing ([Building Pi](https://newsletter.pragmaticengineer.com/p/building-pi-and-what-makes-self-modifying)). AI removes both easily, so I try to remove only the bad kind. The [review check](skills/pr-stacks/SKILL.md#review-check) asks me ten questions about a change before I can call it mine, and the mock-up stage makes me say what I want before anything is built.




[Mike Kentz](https://mikekentz.substack.com/) builds friction bots for education: chatbots that play a difficult colleague or a struggling student, so people rehearse the hard part and get feedback on it ([Does Practicing on an AI Actually Work?](https://mikekentz.substack.com/p/does-practicing-on-an-ai-actually)). In a counseling study he reviews, practice with feedback improved skills and practice alone did not. In [Make Them Teach It](https://mikekentz.substack.com/p/make-them-teach-it), calculus students teach a bot built to reject jargon and slip back; that is the teaching test from A0.3 run as a tool. I want my tools to work that way: rehearse the hard part, not skip it.

</details>

<details><summary><h2 id="build-loop">The build loop</h2></summary>

This is how my agents build a feature, from my first message to a merged pull request ([build-loop](skills/build-loop/SKILL.md)). Everything else in mstack, the skills, the tools and the research, serves some part of it, so it is the quickest way into the rest. One orchestrator plans, briefs the other models and brings me only the decisions that are mine. Other models write the tests, the code and the reviews, and programs decide whatever a program can.

A feature goes through up to four stages: a mock-up I approve first, a pilot that tries the idea on a few cases, a structural stage that builds it properly in small slices, and hardening before a release. A0 is the idea underneath; A1 to A9 each open one part, with its own diagram.

#### The loop on one page

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/map-dark.svg"><img alt="The build loop on one page" src="docs/build-loop/map-light.svg"></picture>

**Start here.** Each box is one of the graphs below, named by its tag. Dashed boxes are rules that apply throughout, not steps.

#### How to read the graphs

<h2 id="sec-key">How to read the graphs</h2><table><tr><th colspan="2">Who acts</th></tr><tr><td><img src="docs/build-loop/key-1.svg" width="64" alt=""></td><td><b>Columns.</b> Each column is who acts: you, a tool, or a model. Headers group them as You, Tools and Models. Time runs down the page.</td></tr><tr><th colspan="2">Boxes</th></tr><tr><td><img src="docs/build-loop/key-2.svg" width="64" alt=""></td><td><b>Model step.</b> A rounded box is something a model does. Its colour is the model's role: red writes tests, green builds, purple is the orchestrator.</td></tr><tr><td><img src="docs/build-loop/key-3.svg" width="64" alt=""></td><td><b>Tool step.</b> A square box with a left stripe is a program, not a model. A box of the same shape around a decision names the tool that makes it.</td></tr><tr><td><img src="docs/build-loop/key-4.svg" width="64" alt=""></td><td><b>Side step.</b> A dashed box starts or checks other work without blocking the main flow.</td></tr><tr><td><img src="docs/build-loop/key-5.svg" width="64" alt=""></td><td><b>Hidden tests.</b> Yellow marks hidden tests and the sealed store that keeps them out of the builder's sight.</td></tr><tr><td><img src="docs/build-loop/key-6.svg" width="64" alt=""></td><td><b>Tests from code.</b> White marks white-box tests, written after reading the finished code.</td></tr><tr><th colspan="2">Marks on a tool</th></tr><tr><td><img src="docs/build-loop/key-7.svg" width="64" alt=""></td><td><b>Legible core.</b> A tool that shows the state of things so nobody has to guess: vigil, agentpace and Test Quest.</td></tr><tr><td><img src="docs/build-loop/key-8.svg" width="64" alt=""></td><td><b>Grey area.</b> A program whose answer leans partly on a model or on me, so it is not a legible core yet.</td></tr><tr><th colspan="2">Decisions</th></tr><tr><td><img src="docs/build-loop/key-9.svg" width="64" alt=""></td><td><b>Decision.</b> A question with a yes and a no. Its sides stretch to fit the question.</td></tr><tr><td><img src="docs/build-loop/key-10.svg" width="64" alt=""></td><td><b>Score decision.</b> The small radar marks a decision made from the review scores (see Scores below).</td></tr><tr><td><img src="docs/build-loop/key-11.svg" width="64" alt=""></td><td><b>Several ways.</b> A box with several exits, one per case, each labelled.</td></tr><tr><th colspan="2">Grouping</th></tr><tr><td><img src="docs/build-loop/key-12.svg" width="64" alt=""></td><td><b>Shared box.</b> A dashed rounded box groups steps that share one question, or shows an agent that keeps running across several rows.</td></tr><tr><td><img src="docs/build-loop/key-13.svg" width="64" alt=""></td><td><b>In parallel.</b> Rows inside a tinted band with dashed edges happen at the same time.</td></tr><tr><th colspan="2">Flow</th></tr><tr><td><img src="docs/build-loop/key-14.svg" width="64" alt=""></td><td><b>Arrows.</b> Grey is the next step. Green is a yes, red is a no or a failure. Blue dashed is a signal: a wake-up, a note or a question.</td></tr><tr><td><img src="docs/build-loop/key-15.svg" width="64" alt=""></td><td><b>Link.</b> A blue pill on a box's corner jumps to another graph.</td></tr><tr><td><img src="docs/build-loop/key-16.svg" width="64" alt=""></td><td><b>Start · end · branch.</b> Where a graph begins, where it finishes, and where work leaves for another graph while this one goes on.</td></tr><tr><th colspan="2">Why a step exists: the pill above a box</th></tr><tr><td><span>💰 tokens</span></td><td>saves model budget or keeps a cache warm</td></tr><tr><td><span>🛡 quality</span></td><td>catches a defect a person or model would miss</td></tr><tr><td><span>🧠 clarity</span></td><td>keeps me understanding the code and the decisions</td></tr><tr><td><span>⏱ time</span></td><td>saves wall-clock time</td></tr><tr><td><span>🧭 direction</span></td><td>catches a wrong approach while it is still cheap to change</td></tr></table>

#### Scores: how quality is gauged

**Bars per area.** Every review scores the work from 1 to 10 in each of eight areas: legibility, architecture, testability, durability, error paths, concurrency, performance and security. Each area has a bar the review must reach, set by the stage. A pilot is scored only on the three or four areas I agree up front. The structural stage peaks on architecture, because it gets expensive to change later. Hardening raises concurrency, durability and performance.

<p align="center"><img src="docs/review-bars.svg" width="560" alt="Review bars by stage"></p>

<details><summary><h3 id="a1">A1 · Orchestrator</h3></summary>

<a id="a1a"></a>

#### A1.a · From your idea to a planned stage

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a1a-dark.svg"><img alt="A1.a · From your idea to a planned stage" src="docs/build-loop/a1a-light.svg"></picture>

<p><b>Idea first.</b> I bring an idea and its purpose. The orchestrator turns it into a mock-up, often with options side by side; A1.c shows how each version is made and read. Nothing is scoped or estimated yet, because a picture is the cheapest place to find out that we mean different things.</p><p><b>Scoping.</b> Once I approve, the orchestrator scopes the work: the goal, the stage it belongs in, and the scores a review must reach. <i><a href="https://github.com/mikenrafter/agentpace">agentpace</a></i> <span class="core" title="legible core">◎</span> turns the plan into a likely and a late finish time from measured runs, and the orchestrator plans the stage.</p><p><b>Direction runs both ways.</b> I give the purpose, the first idea and some technical direction, and hold all three loosely. What I know shapes the work, and the orchestrator's questions shape what I understand. When I state an approach, it pushes back first: it names trade-offs I didn't raise, offers other approaches, and walks stressors one at a time, asking which parts survive each and what change would let more survive. That is <a href="https://leanpub.com/residuality">residuality theory</a>, from <a href="https://www.open.ac.uk/people/node/55536">Barry O'Reilly</a>.</p><p><b>Tools that teach.</b> <i><a href="https://github.com/mikenrafter/residual">residual-cli</a></i> <span class="grey" title="grey area: a program plus judgement">◐</span> teaches me the most: walking stressors against a design shows which parts of my picture hold and which were assumptions. <i><a href="https://github.com/mikenrafter/agentpace">agentpace</a></i> <span class="core" title="legible core">◎</span> shows how far my sense of a job's size is from measured runs, and the review log and <b><a href="skills/retro/SKILL.md">retro</a></b>s show which of my calls cost rounds.</p>

<ul><li>⏱ <b>Time.</b> agentpace estimates from measured runs, so the plan carries a real finish time, not a guess.</li><li>🧠 <b>Clarity.</b> Neon reads the mock-up the way a stranger would, at the same time I do.</li><li>🧭 <b>Direction.</b> A picture to approve comes before any scope or estimate, so nothing is planned around a misunderstanding.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/scoping.md">scoping.md</a></i>)</td><td><b><a href="skills/agentpace/SKILL.md">agentpace</a></b></td><td><b><a href="skills/question-everything/SKILL.md">question-everything</a></b></td><td><b><a href="skills/workset-walkthrough/SKILL.md">workset-walkthrough</a></b></td></tr><tr><th colspan="4">Tools</th></tr><tr><td><i><a href="https://github.com/mikenrafter/residual">residual-cli</a></i> <span title="grey area: a program plus judgement">◐</span></td><td><i><a href="https://github.com/pingdotgg/t3code">T3 Code</a></i></td><td><i><a href="tools/mockup-host/README.md">mock-up kit</a></i> <span title="grey area: a program plus judgement">◐</span></td><td><i><a href="https://github.com/mikenrafter/agentpace">agentpace</a></i> <span title="legible core">◎</span></td></tr><tr><th colspan="4">Influences</th></tr><tr><td colspan="4"><a href="https://leanpub.com/residuality">Barry O'Reilly</a> on residuality; <a href="https://en.wikipedia.org/wiki/Herbert_A._Simon">Herbert Simon</a> on attention as the scarce resource; <a href="https://github.com/johnpcutler">John Cutler</a> on effort proxies that mislead</td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●●●</td><td>agent time ●○○</td><td>cost ●○○</td><td>quality it buys ●●●</td></tr></table>

<a id="a1d"></a>

#### A1.d · A dialect for the task

<p><b>Words first.</b> Before a large piece of work, the orchestrator and I agree its words. A few terms the task depends on are named, defined once and then used everywhere: in my requests, the plan, every brief a delegate gets, the test names and the mock-up labels. <b><a href="skills/workset-walkthrough/SKILL.md">workset-walkthrough</a></b> asks about definitions before anything built on them, and terms that last beyond one task move into the <a href="docs/lexicon.md">lexicon</a>.</p><p><b>Why it matters.</b> A model meeting an undefined word guesses, and two agents guess differently. A delegate starts with no history, so a brief that uses the agreed words carries their meaning with it. One word per idea also makes drift visible: a new synonym in a brief or a review is usually a new idea nobody has defined yet.</p><p><b>Building a dialect.</b> A dialect grows with the work. The orchestrator proposes a term when I keep describing the same thing in different words, and I accept, rename or reject it. My working guess, from <a href="research/25-transcoding.md">transcoding</a>, is that the words held shape what can be seen and combined, so a sharper vocabulary widens what the agents and I can notice.</p>

<table><tr><th colspan="4">Skills</th></tr><tr><td colspan="2"><b><a href="skills/workset-walkthrough/SKILL.md">workset-walkthrough</a></b></td><td colspan="2"><b><a href="skills/writing-copy/SKILL.md">writing-copy</a></b></td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●●○</td><td>agent time ●○○</td><td>cost ●○○</td><td>quality it buys ●●○</td></tr></table>

<a id="a1c"></a>

#### A1.c · How a mock-up gets made

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a1c-dark.svg"><img alt="A1.c · How a mock-up gets made" src="docs/build-loop/a1c-light.svg"></picture>

<p><b>One file per version.</b> I ask in a <i><a href="https://github.com/pingdotgg/t3code">T3 Code</a></i> thread, with an idea, a note or a sketch. The orchestrator writes the mock-up itself as one self-contained HTML file, a new file for each version, and the <i><a href="tools/mockup-host/README.md">mock-up kit</a></i> <span class="grey" title="grey area: a program plus judgement">◐</span> opens it as a launcher inside the same thread. The orchestrator never hands a mock-up to another agent, because the picture is where my intent and its understanding meet.</p><p><b>Notes on the page.</b> I pin notes to any element, at phone width or wide. Neon reads the same version at the same time, for legibility only. The kit sends my notes back as model context, halfway through a long page or when I press Done, so the next version starts while I keep reading. Nothing is copied, pasted or described from memory.</p><p><b>Why it is fast.</b> Before the kit, each round meant a screenshot, a chat message describing where the problem was, and a guess at which box I meant. Now a note names its element, its version and the width I saw it at. A loop that took an evening of back-and-forth takes a handful of versions in an hour.</p>

<ul><li>⏱ <b>Time.</b> Notes reach the orchestrator as context, pinned to the element they are about, so nothing is retyped or described from memory.</li><li>🧠 <b>Clarity.</b> A note is pinned to the element it is about, so the orchestrator never guesses which box I meant.</li><li>🧭 <b>Direction.</b> One file per version keeps every earlier picture, so a reversal costs a click, not a redraw.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td colspan="2"><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/ui.md">ui.md</a></i>)</td><td colspan="2"><b><a href="skills/writing-copy/SKILL.md">writing-copy</a></b></td></tr><tr><th colspan="4">Tools</th></tr><tr><td colspan="2"><i><a href="https://github.com/pingdotgg/t3code">T3 Code</a></i></td><td colspan="2"><i><a href="tools/mockup-host/README.md">mock-up kit</a></i> <span title="grey area: a program plus judgement">◐</span></td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●●●</td><td>agent time ●○○</td><td>cost ●○○</td><td>quality it buys ●●●</td></tr></table>

<a id="a1b"></a>

#### A1.b · Running a stage

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a1b-dark.svg"><img alt="A1.b · Running a stage" src="docs/build-loop/a1b-light.svg"></picture>

<p><b>Starting runs.</b> The plan names a stage: a <b>pilot</b>, structural work, or <b>hardening</b>. The orchestrator starts the agents for it, and each run becomes one item on a vigil hold. vigil keeps the session open and wakes the orchestrator when a run ends, so nothing waits on a person polling. vigil usage reports how much of each usage window is left, which decides who can be started next.</p><p><b>Steering and shipping.</b> About five minutes into each run the orchestrator checks it and steers. When the stage is done it ships it: a pilot goes to me to try, anything else becomes a PR or a release. I sign off and pick the next stage. Meanwhile my time is free: I can work with the orchestrator, step away, or answer inbox questions when I like.</p>

<ul><li>💰 <b>Tokens.</b> vigil holds the session while runs work, so the cache stays warm and nobody polls.</li><li>💰 <b>Tokens.</b> Usage readings decide who can be started next.</li><li>🧭 <b>Direction.</b> A check five minutes in catches a wrong turn before it costs a whole run.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td colspan="2"><b><a href="skills/build-loop/SKILL.md">build-loop</a></b></td><td><b><a href="skills/vigil/SKILL.md">vigil</a></b></td><td><b><a href="skills/agentpace/SKILL.md">agentpace</a></b></td></tr><tr><th colspan="4">Tools</th></tr><tr><td colspan="4"><i><a href="docs/tools/vigil.md">vigil</a></i> <span title="legible core">◎</span></td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●○○</td><td>cost ●●○</td><td>quality it buys ●●○</td></tr></table>

</details>

<details><summary><h3 id="a2">A2 · Pilot</h3></summary>

<a id="a2a"></a>

#### A2.a · Pilot tests and the first build

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a2a-dark.svg"><img alt="A2.a · Pilot tests and the first build" src="docs/build-loop/a2a-light.svg"></picture>

<p><b>Agreeing the scores.</b> A <b>pilot</b> tries an idea on a few cases before committing to it. I agree three or four scores with the orchestrator, and review-ledger records them. Red writes the tests: normal ones first, then hidden ones (A3.a explains both).</p><p><b>Checking the tests.</b> The same two checks as in structural work ask whether each test fails for the reason it claims: Test Quest mechanically, the orchestrator by reading the failure. Then green builds behind a flag while the <b>spec gate</b> tries <b>fake code</b> against the tests. Only targeted tests run, so I can try an iteration build as soon as they pass.</p>

<ul><li>🛡 <b>Quality.</b> A test that fails for the wrong reason proves nothing.</li><li>🛡 <b>Quality.</b> Fake code that passes the tests shows a missing test.</li><li>⏱ <b>Time.</b> Only targeted tests run, so I can try a build sooner.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td colspan="2"><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/scoping.md">scoping.md</a></i>)</td><td><b><a href="skills/test-quality/SKILL.md">test-quality</a></b></td><td><b><a href="skills/question-everything/SKILL.md">question-everything</a></b></td></tr><tr><th colspan="4">Tools</th></tr><tr><td colspan="2"><i><a href="docs/tools/review-ledger.md">review-ledger</a></i> <span title="grey area: a program plus judgement">◐</span></td><td><i><a href="docs/tools/testquest.md">Test Quest</a></i> <span title="legible core">◎</span></td><td><i><a href="skills/build-loop/references/holdouts.md">holdout</a></i></td></tr><tr><th colspan="4">Influences</th></tr><tr><td colspan="4"><a href="https://github.com/danluu">Dan Luu</a>, and his <a href="https://danluu.com/agentic-testing/">How well do agents use test and verification techniques?</a>, on why agents need their tests checked</td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●●○</td><td>agent time ●●○</td><td>cost ●●○</td><td>quality it buys ●●○</td></tr></table>

<a id="a2b"></a>

#### A2.b · Pilot reviews and your go-ahead

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a2b-dark.svg"><img alt="A2.b · Pilot reviews and your go-ahead" src="docs/build-loop/a2b-light.svg"></picture>

<p><b>Reviews.</b> My feedback from trying it starts the reviews. Round 1 goes to a model bundle different from the one that wrote the code. Round 2 always goes to Fable, even when round 1 passed, because a pilot is where a wrong direction is cheapest to drop. Findings outside the agreed scores are held for later (A4.d).</p><p><b>Finishing a pilot.</b> When the scores are met and I approve, a stability check picks a few small fixes and the pilot is done. If not, the orchestrator steps back and asks Fable what to change. Going structural is my decision.</p>

<ul><li>🧭 <b>Direction.</b> Fable always reviews a pilot, because a wrong direction is cheapest to drop here.</li><li>⏱ <b>Time.</b> Findings outside the agreed scores wait, so the pilot stays small.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td colspan="2"><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/review.md">review.md</a></i>)</td><td colspan="2"><b><a href="skills/technical-excellence/SKILL.md">technical-excellence</a></b></td></tr><tr><th colspan="4">Tools</th></tr><tr><td colspan="2"><i><a href="docs/tools/review-ledger.md">review-ledger</a></i> <span title="grey area: a program plus judgement">◐</span></td><td colspan="2"><i><a href="skills/build-loop/references/nitpicks.md">nitpick vault</a></i></td></tr><tr><th colspan="4">Influences</th></tr><tr><td colspan="4"><a href="https://github.com/t3dotgg">Theo Browne</a>, whose review council shows scores rising over rounds</td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●●○</td><td>agent time ●○○</td><td>cost ●●○</td><td>quality it buys ●●○</td></tr></table>

</details>

<details><summary><h3 id="a3">A3 · Structural slice loop</h3></summary>

<a id="a3-overview"></a>

#### A3 overview · Three threads at once

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a3-overview-dark.svg"><img alt="A3 overview · Three threads at once" src="docs/build-loop/a3-overview-light.svg"></picture>

<p><b>Three threads.</b> Red, green and the reviewers run at the same time. Red keeps one thread for the whole feature and writes <b>slice</b> after slice. Green keeps its own thread and builds each slice once red's tests are proven. Nobody polls: vigil wakes green when a slice's tests are ready, and wakes the orchestrator when green finishes a slice. The orchestrator then hands green the next slice, lets red go on if it was waiting, and after every three built slices starts reviewers in new sessions on those three while red and green keep going. A review that says the slices need work comes back to green as a fix round.</p><p><b>Pacing.</b> Red may run at most two slices ahead of green. Here green is still building slice N+1 when red finishes N+2, so writing N+3 would put red three ahead. Red waits instead, and spends the wait writing tests from code green has already finished (A3.d). When green finishes N+1, vigil wakes the orchestrator, which lets red go on. The limit exists because tests written long before their code know less about what will turn out to be hard.</p><p><b>What follows.</b> A3.a to A3.d follow one slice: red writes and proves it, green builds it, its <b>hidden tests</b> run, and red uses its wait.</p>

<ul><li>💰 <b>Tokens.</b> Red and green each keep one thread, so the context they built is reused.</li><li>🛡 <b>Quality.</b> Red's waiting time goes into tests from the finished code.</li><li>⏱ <b>Time.</b> A small slice is quick to test and quick to triage when it fails; a large change takes far longer to pin down, so slicing keeps each agent close to its last known-good state and closer to true test-driven development.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td colspan="4"><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/slices.md">slices.md</a></i>, <i><a href="skills/build-loop/references/threads.md">threads.md</a></i>)</td></tr><tr><th colspan="4">Tools</th></tr><tr><td colspan="4"><i><a href="docs/tools/vigil.md">vigil</a></i> <span title="legible core">◎</span></td></tr><tr><th colspan="4">Influences</th></tr><tr><td colspan="4"><a href="https://github.com/danluu">Dan Luu</a> and <a href="https://github.com/yosefk">Yossi Kreinin</a> on why tests written far ahead miss the hard cases</td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●●●</td><td>cost ●●●</td><td>quality it buys ●●●</td></tr></table>

<a id="a3a"></a>

#### A3.a · Red writes and proves a slice

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a3a-dark.svg"><img alt="A3.a · Red writes and proves a slice" src="docs/build-loop/a3a-light.svg"></picture>

<p><b>Slices.</b> Once I say "go wide", the structural stage builds the feature in slices. A slice is 3 to 8 normal tests and 2 to 4 hidden ones for one small piece of behaviour, covering 2 to 5 methods, which may sit in different modules. A slice may cover more methods only when they all sit in one module. The band is a trial: each slice records its size, its kind of complexity, the model versions and the <b>review rounds</b> it took, and a retro proposes a new band from that. Red writes two kinds of tests for it. Normal tests, with small <b>planted bugs</b> they must catch, go in the checkout, and green will see them. <b>Hidden tests</b> check the same behaviour but stay out of the checkout, so green can't write code that only satisfies the tests it read.</p><p><b>Proving the tests.</b> A failing test proves nothing unless it fails for the reason it claims. Two checks share that job, grouped in the box: Test Quest checks it mechanically, and the orchestrator reads the failure. Then a fresh model on the <b>spec gate</b>, given only the tests, tries to pass them with <b>fake code</b>. If fake code passes, the tests have gaps and go back to red. Last, red writes the hidden tests and seals them. The seal is encryption, but it isn't a security boundary. It only stops an agent from reading them by accident.</p>

<ul><li>🛡 <b>Quality.</b> Fake code that passes shows a gap in the tests.</li><li>🛡 <b>Quality.</b> Tests green never sees keep it from fitting the code to the tests it read.</li><li>🛡 <b>Quality.</b> The seal stops an agent from reading the hidden tests by accident.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td colspan="2"><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/slices.md">slices.md</a></i>, <i><a href="skills/build-loop/references/holdouts.md">holdouts.md</a></i>)</td><td colspan="2"><b><a href="skills/test-quality/SKILL.md">test-quality</a></b></td></tr><tr><th colspan="4">Tools</th></tr><tr><td colspan="2"><i><a href="docs/tools/testquest.md">Test Quest</a></i> <span title="legible core">◎</span></td><td colspan="2"><i><a href="skills/build-loop/references/holdouts.md">holdout</a></i></td></tr><tr><th colspan="4">Influences</th></tr><tr><td colspan="4"><a href="https://github.com/danluu">Dan Luu</a>, and his <a href="https://danluu.com/agentic-testing/">How well do agents use test and verification techniques?</a>, on why agents need a checker like Test Quest; <a href="https://github.com/stuartsul">Sul</a> and <a href="https://cs.stanford.edu/people/chrismre/">Ré</a>, for whom trust moves to the spec</td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●●○</td><td>cost ●●○</td><td>quality it buys ●●●</td></tr></table>

<a id="a3b"></a>

#### A3.b · Green builds the slice

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a3b-dark.svg"><img alt="A3.b · Green builds the slice" src="docs/build-loop/a3b-light.svg"></picture>

<p><b>Building.</b> Green, a different model, builds against tests it did not write, so the code can't simply agree with the tests' blind spots. About five minutes in, the orchestrator reads 1 to 5 of the files green touched and asks 2 or 3 questions, early enough to catch a wrong direction before it costs a <b>slice</b>.</p><p><b>Referees.</b> Programs referee the handoff. A screen change is compared with the signed-off mock-up in screenshot pairs. Test Quest passes the code only when every planted bug is caught. Then the <b>hidden tests</b> are unsealed into a scratch folder, run, and deleted again.</p>

<ul><li>🧭 <b>Direction.</b> Five minutes in is early enough that little work is sunk.</li><li>🛡 <b>Quality.</b> A screen is checked against the mock-up in pictures, not prose.</li><li>🛡 <b>Quality.</b> Planted bugs prove the tests can catch a real mistake.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td colspan="2"><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/slices.md">slices.md</a></i>, <i><a href="skills/build-loop/references/ui.md">ui.md</a></i>)</td><td><b><a href="skills/test-quality/SKILL.md">test-quality</a></b></td><td><b><a href="skills/ratchets/SKILL.md">ratchets</a></b></td></tr><tr><th colspan="4">Tools</th></tr><tr><td><i><a href="docs/tools/testquest.md">Test Quest</a></i> <span title="legible core">◎</span></td><td colspan="2"><i><a href="docs/tools/look-check.md">look check</a></i> <span title="grey area: a program plus judgement">◐</span></td><td><i><a href="skills/build-loop/references/holdouts.md">holdout</a></i></td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●●○</td><td>cost ●●○</td><td>quality it buys ●●●</td></tr></table>

<a id="a3c"></a>

#### A3.c · Hidden tests run, then join the suite

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a3c-dark.svg"><img alt="A3.c · Hidden tests run, then join the suite" src="docs/build-loop/a3c-light.svg"></picture>

<p><b>When a hidden test fails.</b> If a hidden test fails, green hears what failed, never the test itself, and gets two tries. After that the orchestrator decides from the required score for that area.</p><p><b>Guidance or release.</b> For an area that must score 9 or more, the <b>hidden tests</b> never reach green: the orchestrator gives guidance, and if that isn't enough the <b>slice</b> stays blocked with the reason recorded. Below 9 it has a second option, release. Release unseals the failing hidden tests into the checkout as normal tests, so green can read exactly what they check. The slice loses those tests as a blind check, which is a fair trade only where the bar is lower.</p><p><b>Release.</b> When the slice moves to review, every hidden test joins the slice’s commit as a normal test. The sealed file stays as a record of what was held back. vigil marks the slice done and wakes whoever waits on it.</p>

<ul><li>🛡 <b>Quality.</b> Green hears what failed, never the hidden test, so the test stays useful.</li><li>🧠 <b>Clarity.</b> Released tests join the suite, where reviewers and I can read them.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td colspan="2"><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/holdouts.md">holdouts.md</a></i>)</td><td colspan="2"><b><a href="skills/test-quality/SKILL.md">test-quality</a></b></td></tr><tr><th colspan="4">Tools</th></tr><tr><td colspan="2"><i><a href="skills/build-loop/references/holdouts.md">holdout</a></i></td><td colspan="2"><i><a href="docs/tools/vigil.md">vigil</a></i> <span title="legible core">◎</span></td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●●○</td><td>cost ●○○</td><td>quality it buys ●●●</td></tr></table>

<a id="a3d"></a>

#### A3.d · Pacing and review cadence

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a3d-dark.svg"><img alt="A3.d · Pacing and review cadence" src="docs/build-loop/a3d-light.svg"></picture>

<p><b>Two slices ahead.</b> Red stays at most two slices ahead, because tests written long before the code tend to know less about what challenges will emerge (Dan Luu, Yossi Kreinin). While it waits, it reads finished slices and adds tests from the code, the white-box tests, in their own commits so they never block green.</p><p><b>Why white-box tests find gaps.</b> White-box tests find gaps because their writer can see what the code actually does: the early return, the boundary off by one, the cache that never empties. A test written from the spec can't aim at branches it doesn't know exist.</p><p><b>Review cadence.</b> Every three slices the orchestrator starts a <b>review round</b> (A4). Meanwhile I'm free: I can work with the orchestrator, step away, or answer questions in the inbox when I like.</p>

<ul><li>🛡 <b>Quality.</b> Tests written far ahead of the code know less about what will be hard.</li><li>💰 <b>Tokens.</b> One review round per three slices costs less than one per slice.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td colspan="2"><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/slices.md">slices.md</a></i>)</td><td colspan="2"><b><a href="skills/test-quality/SKILL.md">test-quality</a></b></td></tr><tr><th colspan="4">Tools</th></tr><tr><td colspan="2"><i><a href="docs/tools/vigil.md">vigil</a></i> <span title="legible core">◎</span></td><td colspan="2"><i><a href="docs/tools/review-ledger.md">review-ledger</a></i> <span title="grey area: a program plus judgement">◐</span></td></tr><tr><th colspan="4">Influences</th></tr><tr><td colspan="4"><a href="https://github.com/danluu">Dan Luu</a>, <a href="https://github.com/yosefk">Yossi Kreinin</a></td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●●○</td><td>cost ●●○</td><td>quality it buys ●●○</td></tr></table>

</details>

<details><summary><h3 id="a4">A4 · Review ladder</h3></summary>

<a id="a4a"></a>

#### A4.a · One review round

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a4a-dark.svg"><img alt="A4.a · One review round" src="docs/build-loop/a4a-light.svg"></picture>

<p><b>A round.</b> Every round works the same way. A reviewer in a new session gets the brief, the commit and the review log, and scores each area. review-ledger records the scores. The orchestrator challenges the review once (Fable's, twice), because a reviewer's first pass mixes real findings with noise. If every score is high enough the round passes; if not, it goes to a fixer.</p>

<ul><li>🛡 <b>Quality.</b> A challenge separates real findings from noise before anyone fixes them. This matters most with cheaper models, which raise more noise.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td colspan="2"><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/review.md">review.md</a></i>, <i><a href="skills/build-loop/references/bars.md">bars.md</a></i>)</td><td colspan="2"><b><a href="skills/technical-excellence/SKILL.md">technical-excellence</a></b></td></tr><tr><th colspan="4">Tools</th></tr><tr><td colspan="4"><i><a href="docs/tools/review-ledger.md">review-ledger</a></i> <span title="grey area: a program plus judgement">◐</span></td></tr><tr><th colspan="4">Influences</th></tr><tr><td colspan="4"><a href="https://github.com/t3dotgg">Theo Browne</a> on review scores; <a href="https://www.fire.org/about-us/our-team/john-coleman">John Coleman</a> on assigned stances in deliberation; <a href="https://github.com/apenwarr">Avery Pennarun</a>: a comment that keeps coming back should become a check</td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●●○</td><td>cost ●●○</td><td>quality it buys ●●●</td></tr></table>

<a id="a4b"></a>

#### A4.b · The ladder across rounds

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a4b-dark.svg"><img alt="A4.b · The ladder across rounds" src="docs/build-loop/a4b-light.svg"></picture>

<p><b>Alternating reviewers.</b> Rounds alternate between reviewer bundles so no model reviews its own blind spots twice. Each short round goes to a fixer in a new session, and the next round reviews the new commit. Round 3 is Fable's: it decides whether the work can ship.</p><p><b>Stepping back.</b> If round 3 is still short, the approach itself is suspect. The orchestrator steps back and asks Fable what to change, and I decide whether the new approach changes scope. Rounds 4 and 5 review the rebuild. Five rounds still short is stuck, and comes to me.</p>

<p><b>Fix size.</b> Each fix round has a soft allowance of 200 credited core lines per critical finding it answers. It uses the same count as PR size: source code minus comment and body-blank credits, minus capped added-doc credit, floored at zero, plus non-source additions. An over-budget fix shortens the review by one round. <a href="skills/build-loop/references/line-counts.md">Line counts</a> defines the exemptions and schedule.</p>

<ul><li>🛡 <b>Quality.</b> Alternating reviewers means each model's blind spots get a different reader.</li><li>🧭 <b>Direction.</b> A third short round means the approach is suspect, not just the code.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td colspan="2"><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/review-v2.md">review-v2.md</a></i>)</td><td colspan="2"><b><a href="skills/deliberate-changes/SKILL.md">deliberate-changes</a></b></td></tr><tr><th colspan="4">Tools</th></tr><tr><td colspan="4"><i><a href="docs/tools/review-ledger.md">review-ledger</a></i> <span title="grey area: a program plus judgement">◐</span></td></tr><tr><th colspan="4">Influences</th></tr><tr><td colspan="4"><a href="https://alignment.anthropic.com/2025/bumpers/">Anthropic</a>'s "many independent catches" (defense in depth)</td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●●○</td><td>agent time ●●○</td><td>cost ●●●</td><td>quality it buys ●●●</td></tr></table>

<a id="a4c"></a>

#### A4.c · Checkpoint and second opinion

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a4c-dark.svg"><img alt="A4.c · Checkpoint and second opinion" src="docs/build-loop/a4c-light.svg"></picture>

<p><b>Second opinion.</b> A pass in round 1 or 2 is suspiciously easy, so a fresh model gives a second opinion first: Opus, or Sol when Claude's budget is low. A pass from round 3 on has already been argued over, so it skips that.</p><p><b>Stability check.</b> Either way the stability check picks at most two small fixes from the held list (A4.d) and fixes them without another round. Then I sign off.</p>

<ul><li>🛡 <b>Quality.</b> An easy early pass gets a fresh second look.</li><li>💰 <b>Tokens.</b> Up to two small fixes go in without paying for another round.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td colspan="4"><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/review.md">review.md</a></i>, <i><a href="skills/build-loop/references/nitpicks.md">nitpicks.md</a></i>)</td></tr><tr><th colspan="4">Tools</th></tr><tr><td colspan="4"><i><a href="docs/tools/review-ledger.md">review-ledger</a></i> <span title="grey area: a program plus judgement">◐</span></td></tr><tr><th colspan="4">Influences</th></tr><tr><td colspan="4"><a href="https://github.com/t3dotgg">Theo Browne</a>, via Anthropic's review telemetry: about 1.3 rounds to pass</td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●○○</td><td>cost ●○○</td><td>quality it buys ●●○</td></tr></table>

<a id="a4d"></a>

#### A4.d · Where a finding goes

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a4d-dark.svg"><img alt="A4.d · Where a finding goes" src="docs/build-loop/a4d-light.svg"></picture>

<p><b>Sorting.</b> Every finding from every round is sorted before anyone fixes it. Fix a finding this round only if it’s needed to pass and has a realistic case under the threat model. A pre-existing problem goes on the follow-up list, outside this PR. A finding with no realistic case waits for <b>hardening</b>. A small fix is held while bigger issues are open, so small fixes never crowd out the work that decides whether the change ships. Ordinary review briefs hide both held lists.</p><p><b>Picking small fixes.</b> After a passing round 3 (round 2 in a <b>pilot</b>), Fable picks from the held small fixes. The orchestrator fixes up to two of them without another <b>review round</b>. The ledger closes the rest as discarded and keeps them visible. It records Fable’s reply, including why each chosen fix was kept.</p><p>Audit and retro findings each get an audit-list entry. They wait for a planned slice and review.</p>

<ul><li>🧠 <b>Clarity.</b> Pre-existing problems stay out of the PR, so the PR reads as one change.</li><li>🧭 <b>Direction.</b> Small fixes wait while the issues that decide shipping are open.</li><li>💰 <b>Tokens.</b> Two small fixes without a new round saves a whole review.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td colspan="2"><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/nitpicks.md">nitpicks.md</a></i>)</td><td><b><a href="skills/comment-audit/SKILL.md">comment-audit</a></b></td><td><b><a href="skills/retro/SKILL.md">retro</a></b></td></tr><tr><th colspan="4">Tools</th></tr><tr><td colspan="2"><i><a href="docs/tools/review-ledger.md">review-ledger</a></i> <span title="grey area: a program plus judgement">◐</span></td><td colspan="2"><i><a href="skills/build-loop/references/nitpicks.md">nitpick vault</a></i></td></tr><tr><th colspan="4">Influences</th></tr><tr><td colspan="4"><a href="https://github.com/matheusml">Matheus Lima</a> on documenting the complexity you avoided</td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●○○</td><td>cost ●○○</td><td>quality it buys ●●○</td></tr></table>

</details>

<details><summary><h3 id="a6">A6 · Hardening</h3></summary>

<a id="a6a"></a>

#### A6.a · Full scores and the held lists

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a6a-dark.svg"><img alt="A6.a · Full scores and the held lists" src="docs/build-loop/a6a-light.svg"></picture>

<p><b>Full bars.</b> Before a PR or a release, hardening opens a new review phase with every score at its full bar. The orchestrator gathers everything held back so far: findings held for later and the audit list.</p><p><b>Hardening slices.</b> It plans those items as slices. Red writes thorough tests for every item, including edge cases, green fixes what fails, and the full test suite runs on a sandbox. <b>Review rounds</b> follow the ladder (A4) at full scores.</p>

<ul><li>🛡 <b>Quality.</b> Everything held back is gathered, so nothing is lost before release.</li><li>⏱ <b>Time.</b> Full runs go to a sandbox, so this machine stays free.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td colspan="2"><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/phases.md">phases.md</a></i>)</td><td><b><a href="skills/adaptive-hardening/SKILL.md">adaptive-hardening</a></b></td><td><b><a href="skills/test-quality/SKILL.md">test-quality</a></b></td></tr><tr><th colspan="4">Tools</th></tr><tr><td colspan="2"><i><a href="docs/tools/review-ledger.md">review-ledger</a></i> <span title="grey area: a program plus judgement">◐</span></td><td colspan="2"><i><a href="skills/boat/SKILL.md">sandbox</a></i></td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●●○</td><td>cost ●●●</td><td>quality it buys ●●●</td></tr></table>

<a id="a6b"></a>

#### A6.b · Review bots and the merge

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a6b-dark.svg"><img alt="A6.b · Review bots and the merge" src="docs/build-loop/a6b-light.svg"></picture>

<p><b>Weighing bot findings.</b> Review bots read each push. The orchestrator weighs each finding by how much it really matters. A real bug gets fixed in every case, with a failing test first. A rare or pre-existing issue gets a one-line reply and goes on the follow-up list. A matter of taste, or a wrong finding, gets a one-line reply with proof.</p><p><b>Pushes.</b> Fixes go out as one push per pass, and after three passes only real bugs are fixed. When every finding has an answer, I merge or release.</p>

<ul><li>💰 <b>Tokens.</b> One push per pass keeps the bots from re-reviewing half-done fixes.</li><li>⏱ <b>Time.</b> Rare or old issues get a one-line reply and a follow-up, not a fix now.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td colspan="2"><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/bots.md">bots.md</a></i>)</td><td><b><a href="skills/pr-stacks/SKILL.md">pr-stacks</a></b></td><td><b><a href="skills/publishing-scrub/SKILL.md">publishing-scrub</a></b></td></tr><tr><th colspan="4">Tools</th></tr><tr><td colspan="4"><i><a href="skills/build-loop/references/bots.md">review bots</a></i></td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●●○</td><td>agent time ●●○</td><td>cost ●●○</td><td>quality it buys ●●○</td></tr></table>

</details>

<details><summary><h3 id="a8">A8 · Choosing a model</h3></summary>

<a id="a8a"></a>

#### A8.a · Who builds

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a8a-dark.svg"><img alt="A8.a · Who builds" src="docs/build-loop/a8a-light.svg"></picture>

<p><b>Reuse first.</b> A builder or fixer whose last thread still has room and a warm cache is reused, since starting fresh costs time and tokens. Otherwise the Claude budget decides: Sonnet or Opus when it's healthy, Sol when it's low.</p>

<ul><li>💰 <b>Tokens.</b> A thread with room and a warm cache is cheaper than a new session.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td colspan="4"><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/roles.md">roles.md</a></i>, <i><a href="skills/build-loop/references/slots.md">slots.md</a></i>, <i><a href="skills/build-loop/references/budget.md">budget.md</a></i>)</td></tr><tr><th colspan="4">Tools</th></tr><tr><td colspan="4"><i><a href="docs/tools/vigil.md">vigil</a></i> <span title="legible core">◎</span></td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●○○</td><td>cost ●○○</td><td>quality it buys ●●○</td></tr></table>

<a id="a8b"></a>

#### A8.b · Who reviews, and why they alternate

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a8b-dark.svg"><img alt="A8.b · Who reviews, and why they alternate" src="docs/build-loop/a8b-light.svg"></picture>

<p><b>Never the author.</b> Each review type has its own rule. The common thread is that a reviewer never shares a bundle with the author, because a model tends to approve the mistakes it would make itself. Alternating models across rounds means each one's blind spots get a second, different reader.</p><p><b>The rules per review.</b> A <b>second opinion</b> is a fresh session, and the last one in <b>hardening</b> is always Opus. In rounds 1–2 and 4–5 the reviewer comes from a different bundle than the author; the same model is fine when it is cheaper and did not write the code. The <b>spec gate</b> is never the model that wrote the tests.</p>

<ul><li>🛡 <b>Quality.</b> A reviewer never shares a model bundle with the author.</li><li>💰 <b>Tokens.</b> Neon reads for legibility only, to spend its budget where it is strongest.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td colspan="4"><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/roles.md">roles.md</a></i>, <i><a href="skills/build-loop/references/reviewers.md">reviewers.md</a></i>, <i><a href="skills/build-loop/references/providers.md">providers.md</a></i>)</td></tr><tr><th colspan="4">Tools</th></tr><tr><td colspan="4"><i><a href="docs/tools/review-ledger.md">review-ledger</a></i> <span title="grey area: a program plus judgement">◐</span></td></tr><tr><th colspan="4">Influences</th></tr><tr><td colspan="4"><a href="https://alignment.anthropic.com/2025/bumpers/">Anthropic</a>'s "many independent catches" (defense in depth)</td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●○○</td><td>cost ●○○</td><td>quality it buys ●●●</td></tr></table>

<a id="a8c"></a>

#### A8.c · The models, their quirks, and what it costs

<p><b>Plan sizes.</b> My plans set the budgets: $100 a month for Claude (Opus and Fable), $100 for ChatGPT (Codex, which runs Sol) and $20 for Google's Pro plan (Antigravity, which runs Neon and a separate Sonnet pool). The two $100 plans carry the building and reviewing; the $20 plan is why Neon reads only for legibility.</p><p><b>How I got here.</b> I started on a $20 enterprise GitHub Copilot plan, moved to a personal Copilot plan, then added Claude and Cursor beside Copilot. Codex replaced Copilot, and later I dropped Cursor to spend more on Claude and Codex. Neon came last. Each change came from asking where the next dollar buys the most, and I keep asking.</p><p><b>Behaviour names.</b> Each model also has a name for how it behaves, drawn from what it found and missed in my review logs. The names are provisional and I don't use them strictly; they describe a habit, not a ranking. A model plus the interventions for its quirks is one <b>bundle</b>, and wherever two seats must stay apart, such as reviewer and author, the bundles must differ.</p><table><tr><th>Model and behaviour name</th><th>Bundle</th><th>Where it works</th><th>Quirk → what we do</th></tr><tr><td rowspan="3">Opus (Claude)<br><i>Copy mechanic</i></td><td>none</td><td>orchestrator</td><td>none logged that needs an intervention</td></tr><tr><td rowspan="2"><code>opus-review</code></td><td rowspan="2">reviewer; the last review in <b>hardening</b></td><td>widens a review into untouched code → names the consequence before it widens</td></tr><tr><td>mixes accepted limits in with defects → keeps the two apart</td></tr><tr><td rowspan="2">Fable (Claude)<br><i>Practical closer</i></td><td rowspan="2"><code>fable</code></td><td rowspan="2">round 3, the <b>step back</b>, the nitpick cull</td><td>hedges when it should decide → told to say plainly what it thinks, and when to ship</td></tr><tr><td>refuses legitimate security work most often → security and firmware work goes to a model lower on the refusal ranking</td></tr><tr><td rowspan="2">Sonnet (Claude, via Antigravity first)<br><i>Assumption setter</i></td><td rowspan="2"><code>sonnet-delegate</code></td><td rowspan="2">builder</td><td>waited on remote builds with sleep loops → attaches to the job by ID</td></tr><tr><td>fills open choices with its own defaults → the 5-minute check reads those choices</td></tr><tr><td rowspan="9">Sol (Codex)<br><i>Contract cartographer</i></td><td rowspan="2"><code>sol-build</code></td><td rowspan="2">red, <b>hidden tests</b>, builder</td><td>filled my local disk → heavy builds run on a remote sandbox</td></tr><tr><td>writes new code where code exists → names the code it reused</td></tr><tr><td><code>sol-impl</code></td><td>fix rounds</td><td>patches the one instance a finding names → names the mechanism and fixes that</td></tr><tr><td rowspan="2"><code>sol-ui-build</code></td><td rowspan="2">screens</td><td>drops elements of the approved mock-up → lists every element and state, and checks each off</td></tr><tr><td>rebuilds a reference style from scratch → a test compares computed styles with the reference</td></tr><tr><td rowspan="2"><code>sol-verdict</code>, <code>sol-oracle</code></td><td rowspan="2">review seats</td><td>keeps working long after its verdict → briefs end at the verdict; a late run is read once and cancelled</td></tr><tr><td>asks for changes beyond the agreed contract → ties each to the contract, alternatives as questions</td></tr><tr><td><code>sol-tier2</code></td><td>whole-diff review</td><td>reviews piecemeal → reads the spec and the whole diff first, and leads with the mechanism</td></tr><tr><td>none</td><td>never: mock-up checks, PR bodies, copy</td><td>can't judge a screen and ignores written formats → routed to another model</td></tr><tr><td rowspan="3">Neon (Gemini, Antigravity)<br><i>not named yet</i></td><td rowspan="3"><code>neon</code></td><td rowspan="3">mock-up legibility reads</td><td>re-reads its whole context at full price after 5 idle minutes → a fresh session past ~100k</td></tr><tr><td>stopped with work still running → briefs forbid ending a turn mid-task</td></tr><tr><td>reported unmeasured work as done → every claim names its measurement</td></tr><tr><td>Hydrogen (Gemini)<br><i>not named yet</i></td><td><code>hydrogen-parity</code></td><td>bounded builds with a measured target</td><td>wrote twice the code with fewer tests → its diffs are reviewed for size</td></tr></table><p>Every quirk, with when it was seen and what we do about it, is in <a href="docs/model-quirks.md">model-quirks.md</a>.</p><p><b>What it has cost.</b> Since I moved to this loop, the quality of what I ship has gone up, and so has what I spend. Iteration time has split: the early phases (mock-ups, <b>pilots</b>, the first <b>slices</b>) are much faster, and the final PRs take longer, because the reviews and hardening sit there. That is the trade-off I want. Cost, and the time on final PRs, are what I'm working to bring down.</p>

<table><tr><th colspan="1">Skills</th></tr><tr><td><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/slots.md">slots.md</a></i>, <i><a href="skills/build-loop/references/quirks.md">quirks.md</a></i>, <i><a href="skills/build-loop/references/dequirk.md">dequirk.md</a></i>)</td></tr></table>

<a id="a8d"></a>

#### A8.d · How the models compare, and what interventions buy
<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/models-radar-opus55-opus56-dark.svg"><img alt="Opus 5.5 and Opus 5.6: coherency, capability and efficiency radar" src="docs/build-loop/models-radar-opus55-opus56-light.svg"></picture>
<p>Opus 5.5 remains the orchestrator. Opus 5.6 is the more capable, quirkier delegator and implementer; its six score changes are proposals.</p>

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/models-radar-astra-sol-dark.svg"><img alt="Astra and Sol 6.1: coherency, capability and efficiency radar" src="docs/build-loop/models-radar-astra-sol-light.svg"></picture>
<p>Astra runs at high effort. Its six scores are the midpoint of Sol 6.1 and Opus 5.5 before interventions. Astra has no assumed intervention lifts.</p>

<details><summary>New model scores and their sources</summary>

| Axis | Opus 5.5 | Astra | Opus 5.6 proposal |
|---|---:|---:|---:|
| Copy | 8 | 6 | 7 (−1) |
| Juggling | 8 | 7 | 7 (−1) |
| Talking with me | 8 | 6 | 7 (−1) |
| Ceiling | 9 | 9 | 10 (+1) |
| Mild mistakes | 8 | 7 | 9 (+1) |
| Few false refusals | 4 | 5 | 5 (+1) |

<p>Astra is <code>gpt-6.3-astra</code>; Opus 5.5 is <code>claude-opus-5-5</code>; Opus 5.6 is <code>claude-opus-5-6</code>. Opus 5.5 keeps the existing Opus scores. Astra uses the midpoint on each unmodified score axis; these midpoints are all whole numbers. Opus 5.6 subtracts one point from each coherency axis and adds one to each capability axis, pending confirmation. Neither new model has efficiency data in the preserved Slopalytics snapshot, so its three efficiency axes show <b>?</b>.</p>

</details>


<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/models-radar-opus-sol-dark.svg"><img alt="Opus 5.5 and Sol 6.1: coherency, capability and efficiency radar" src="docs/build-loop/models-radar-opus-sol-light.svg"></picture>

<details><summary>Opus 5.5 and Sol 6.1: roles and interventions</summary>

<table><tr><th>Model</th><th>Role or intervention</th><th>Score</th><th>What it means</th></tr><tr><td rowspan="8">Opus 5.5</td><td>role: Orchestrator</td><td>1.26 × floor</td><td>clears its key axes</td></tr><tr><td>role: Reviewer</td><td>1.56 × floor</td><td>clears its key axes</td></tr><tr><td>role: Deep research</td><td>1.66 × floor</td><td>clears its key axes</td></tr><tr><td>role: Green builder</td><td>1.43 × floor</td><td>clears its key axes</td></tr><tr><td>role: Red test writer</td><td>1.63 × floor</td><td>clears its key axes; does not hold it</td></tr><tr><td>role: Fix rounds</td><td>1.41 × floor</td><td>clears its key axes</td></tr><tr><td>role: Survey research</td><td>1.68 × floor</td><td>clears its key axes</td></tr><tr><td>intervention</td><td>none</td><td>runs as it comes</td></tr><tr><td rowspan="11">Sol 6.1</td><td>role: Orchestrator</td><td>1.17 × floor</td><td>Talking with me short by 2; does not hold it</td></tr><tr><td>role: Reviewer</td><td>1.47 × floor</td><td>clears its key axes</td></tr><tr><td>role: Deep research</td><td>1.54 × floor</td><td>clears its key axes</td></tr><tr><td>role: Green builder</td><td>1.34 × floor</td><td>clears its key axes</td></tr><tr><td>role: Red test writer</td><td>1.53 × floor</td><td>clears its key axes</td></tr><tr><td>role: Fix rounds</td><td>1.29 × floor</td><td>Cheap short by 0.852746</td></tr><tr><td>role: Survey research</td><td>1.56 × floor</td><td>clears its key axes</td></tr><tr><td>intervention: <code>sol-direct</code></td><td>Copy 4 → 6</td><td>plain sentences in my terms; a new term defined once or dropped</td></tr><tr><td>intervention: <code>sol-verdict</code></td><td>Juggling 6 → 8</td><td>stops at its verdict; receipts for every claim before it says done</td></tr><tr><td>intervention: <code>sol-direct</code></td><td>Talking with me 4 → 6</td><td>states the reading it acts on and leads with a recommendation</td></tr><tr><td>intervention: <code>sol-build</code></td><td>Mild mistakes 6 → 7</td><td>heavy builds on a remote sandbox; names the code it reused</td></tr></table>

</details>

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/models-radar-sol-sonnet-dark.svg"><img alt="Sol 6.1 and Sonnet: coherency, capability and efficiency radar" src="docs/build-loop/models-radar-sol-sonnet-light.svg"></picture>

<details><summary>Sol 6.1 and Sonnet: roles and interventions</summary>

<table><tr><th>Model</th><th>Role or intervention</th><th>Score</th><th>What it means</th></tr><tr><td rowspan="10">Sol 6.1</td><td>role: Reviewer</td><td>1.47 × floor</td><td>clears its key axes</td></tr><tr><td>role: Deep research</td><td>1.54 × floor</td><td>clears its key axes</td></tr><tr><td>role: Green builder</td><td>1.34 × floor</td><td>clears its key axes</td></tr><tr><td>role: Red test writer</td><td>1.53 × floor</td><td>clears its key axes</td></tr><tr><td>role: Fix rounds</td><td>1.29 × floor</td><td>Cheap short by 0.852746</td></tr><tr><td>role: Survey research</td><td>1.56 × floor</td><td>clears its key axes</td></tr><tr><td>intervention: <code>sol-direct</code></td><td>Copy 4 → 6</td><td>plain sentences in my terms; a new term defined once or dropped</td></tr><tr><td>intervention: <code>sol-verdict</code></td><td>Juggling 6 → 8</td><td>stops at its verdict; receipts for every claim before it says done</td></tr><tr><td>intervention: <code>sol-direct</code></td><td>Talking with me 4 → 6</td><td>states the reading it acts on and leads with a recommendation</td></tr><tr><td>intervention: <code>sol-build</code></td><td>Mild mistakes 6 → 7</td><td>heavy builds on a remote sandbox; names the code it reused</td></tr><tr><td rowspan="8">Sonnet</td><td>role: Reviewer</td><td>1.40 × floor</td><td>Ceiling short by 1; does not hold it</td></tr><tr><td>role: Deep research</td><td>1.49 × floor</td><td>Ceiling short by 2; does not hold it</td></tr><tr><td>role: Green builder</td><td>1.31 × floor</td><td>clears its key axes</td></tr><tr><td>role: Red test writer</td><td>1.46 × floor</td><td>clears its key axes</td></tr><tr><td>role: Fix rounds</td><td>1.27 × floor</td><td>Cheap short by 0.883796</td></tr><tr><td>role: Survey research</td><td>1.49 × floor</td><td>clears its key axes</td></tr><tr><td>intervention: <code>sonnet-delegate</code></td><td>Juggling 7 → 8</td><td>attaches to a remote job by ID instead of sleeping</td></tr><tr><td>intervention: <code>5-minute check</code></td><td>Talking with me 6 → 7</td><td>the orchestrator reads its early choices and asks about them</td></tr></table>

</details>

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/models-radar-fable-neon-dark.svg"><img alt="Fable and Neon: coherency, capability and efficiency radar" src="docs/build-loop/models-radar-fable-neon-light.svg"></picture>

<details><summary>Fable and Neon: roles and interventions</summary>

<table><tr><th>Model</th><th>Role or intervention</th><th>Score</th><th>What it means</th></tr><tr><td rowspan="4">Fable</td><td>role: Final reviewer</td><td>1.32 × floor</td><td>clears its key axes</td></tr><tr><td>role: Deep research</td><td>1.52 × floor</td><td>clears its key axes</td></tr><tr><td>role: Legibility read</td><td>1.51 × floor</td><td>clears its key axes; does not hold it</td></tr><tr><td>intervention</td><td>none</td><td>runs as it comes</td></tr><tr><td rowspan="5">Neon</td><td>role: Final reviewer</td><td>1.25 × floor</td><td>clears its key axes; does not hold it</td></tr><tr><td>role: Deep research</td><td>1.39 × floor</td><td>Ceiling short by 1; does not hold it</td></tr><tr><td>role: Legibility read</td><td>1.37 × floor</td><td>clears its key axes</td></tr><tr><td>intervention: <code>neon</code></td><td>Talking with me 7 → 8</td><td>answers check-ins in chat, then continues</td></tr><tr><td>intervention: <code>neon</code></td><td>Mild mistakes 7 → 8</td><td>every performance or completion claim names its measurement</td></tr></table>

</details>

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/models-radar-haiku-luna-dark.svg"><img alt="Haiku and Luna: coherency, capability and efficiency radar" src="docs/build-loop/models-radar-haiku-luna-light.svg"></picture>

<details><summary>Haiku and Luna: roles and interventions</summary>

<table><tr><th>Model</th><th>Role or intervention</th><th>Score</th><th>What it means</th></tr><tr><td rowspan="3">Haiku</td><td>role: Lookup research</td><td>1.38 × floor</td><td>clears its key axes</td></tr><tr><td>role: Mechanical helper</td><td>1.22 × floor</td><td>clears its key axes</td></tr><tr><td>intervention</td><td>none</td><td>runs as it comes</td></tr><tr><td rowspan="3">Luna</td><td>role: Lookup research</td><td>1.32 × floor</td><td>clears its key axes</td></tr><tr><td>role: Mechanical helper</td><td>1.16 × floor</td><td>Fast short by 0.67713</td></tr><tr><td>intervention</td><td>none</td><td>runs as it comes</td></tr></table>

</details>

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/models-radar-hydrogen-terra-dark.svg"><img alt="Hydrogen and Terra: coherency, capability and efficiency radar" src="docs/build-loop/models-radar-hydrogen-terra-light.svg"></picture>

<details><summary>Hydrogen and Terra: roles and interventions</summary>

<table><tr><th>Model</th><th>Role or intervention</th><th>Score</th><th>What it means</th></tr><tr><td rowspan="2">Hydrogen</td><td>role: Survey research</td><td>1.48 × floor</td><td>clears its key axes</td></tr><tr><td>intervention</td><td>none</td><td>runs as it comes</td></tr><tr><td rowspan="2">Terra</td><td>role: Survey research</td><td>1.22 × floor</td><td>clears its key axes</td></tr><tr><td>intervention</td><td>none</td><td>runs as it comes</td></tr></table>

</details>

<p><b>Three groups, nine axes.</b> I judge every model on <b>coherency</b>, whether I can follow it and work with it, <b>capability</b>, what it can do and what a mistake costs, and <b>efficiency</b>, its cost and speed, three axes each. One radar per pair of models that can hold the most of the same roles, in size order, colours matching every diagram. The new pairs compare Opus versions as delegators and builders, then Astra with Sol as Codex reviewers and builders. Existing comparisons stay in place. Family colours stay fixed; circle and square markers distinguish models within a family. Role floors in the new charts are references; assignments remain in A8.a and A8.b.</p><p><b>Reading a chart.</b> On a score axis a dashed line in the model's colour is the model as it comes, the solid line is the model with its interventions, and an arrow shows the lift; a thin, faded line crosses axes with no data; the first table says what each one changes. Shading appears only on the green axes, across the efforts I use: low for a simple task and high for a complex one, Fable always high, Neon at medium. The dashed shapes, in the diagrams' role colours, are the floors of the roles either holds, as A8.a and A8.b assign them; a model below a floor needs an intervention on that axis. A star marks the two axes where a better model would pay most. A ? marks an axis with no data, not a low score.</p><p><b>Versions.</b> Sol ratings describe GPT-6.1 Sol. GPT-6.2 Sol is blacklisted across efforts and bundles because its review findings were insufficiently selective. Minimums, exclusions and bundle provenance are defined in <a href="docs/models.md#model-eligibility-and-bundles">model eligibility</a>. Slopalytics efficiency inputs were refreshed from the 2026-12-16 snapshot for the exact versions below; existing owner ratings retain their 2026-12-04 assessment date. Astra midpoints and the proposed Opus 5.6 deltas follow the 2026-12-28 direction.</p><p><b>Disclaimers.</b> The six score axes are my judgement out of 10, not measurements; only Neon and Hydrogen have a trial behind them, and Haiku, Luna and Terra have only rough scores. Cheap uses cost per task, Fast uses output speed and Few tokens uses tokens per task from <a href="https://slopalytics.com/">Slopalytics</a> (2026-12-16). My own tasks differ. Missing effort metrics retain their previous figures, as marked in the table below. Astra and Opus 5.6 have no prior figures to retain.</p>

<details><summary>Key: axes and marks, with units and sources</summary>

<table><tr><th>Axis or mark</th><th>Measures</th><th>Unit</th><th>Source</th><th>Updated</th></tr><tr><td>Copy, Juggling, Talking with me</td><td>coherency: can I follow it and work with it</td><td>my score out of 10, a judgement, not a measurement</td><td>my review logs, retros and trials</td><td>2026-12-04</td></tr><tr><td>Ceiling, Mild mistakes, Few false refusals</td><td>capability: what it can do, and what a mistake costs</td><td>my score out of 10, a judgement, not a measurement</td><td>the same; false refusals ranked by me</td><td>2026-12-04</td></tr><tr><td>Cheap</td><td>cost per task</td><td>dollars per task; log scale, 10 = cheapest</td><td><a href="https://slopalytics.com/">Slopalytics</a>; missing metrics retain prior figures</td><td>2026-12-16</td></tr><tr><td>Fast</td><td>output speed</td><td>output tokens per second; plotted 10 × this ÷ fastest</td><td><a href="https://slopalytics.com/">Slopalytics</a>; missing metrics retain prior figures</td><td>2026-12-16</td></tr><tr><td>Few tokens</td><td>tokens per task</td><td>tokens per task; log scale, 10 = fewest</td><td><a href="https://slopalytics.com/">Slopalytics</a>; missing metrics retain prior figures</td><td>2026-12-16</td></tr><tr><td>Shaded band</td><td>on efficiency axes, the range across the efforts I run it at</td><td>same as the axis</td><td>mstack build-loop roles.md B6</td><td>2026-12-04</td></tr><tr><td>Dashed line in a model's colour, solid line, arrow</td><td>on score axes: the model as it comes (dashed), with its interventions (solid), and the lift between them</td><td>my score out of 10</td><td>the bundles in build-loop quirks.md</td><td>2026-12-04</td></tr><tr><td>Number at an axis end</td><td>the highest value on that axis in the chart, in the colour of the model that has it</td><td>the axis unit</td><td>as for the axis</td><td>2026-12-04</td></tr><tr><td>Role floor (dashed; a pale tint of the role&#8217;s diagram colour on a dark page, the colour itself on a light one)</td><td>the least a role needs on each axis; below it, a model needs an intervention there. Who holds a role comes from the model decision tree (A8.a, A8.b) where the tree names one; research and the helper go by these floors alone</td><td>the same 0–10 scale as each axis</td><td>my draft, from build-loop roles.md §2b and the quirk tolerances in quirks.md</td><td>2026-12-04</td></tr><tr><td>A star before an axis name</td><td>on each size's chart, the two axes where a better model of that size would pay most</td><td>none</td><td>my draft</td><td>2026-12-04</td></tr></table>

</details>

<details><summary>All models at a glance</summary>

<table><tr><th>Model</th><th>My list</th><th>Holds</th><th>Lifts</th><th>Charts</th></tr><tr><td>Opus 5.6</td><td>Large</td><td>Delegator and implementer, owner direction; scores proposed</td><td>none assumed</td><td>Opus 5.5 and Opus 5.6</td></tr><tr><td>Astra</td><td>Large</td><td>Reviewer and builder fit to confirm</td><td>none assumed</td><td>Astra and Sol 6.1</td></tr><tr><td>Opus 5.5</td><td>Large</td><td>Orchestrator, Reviewer, Deep research, Green builder, Fix rounds, Survey research</td><td>none</td><td>Opus 5.5 and Opus 5.6; Opus 5.5 and Sol 6.1</td></tr><tr><td>Fable</td><td>Large</td><td>Final reviewer, Deep research</td><td>none</td><td>Fable and Neon</td></tr><tr><td>Sol 6.1</td><td>Large</td><td>Reviewer, Red test writer, Deep research, Green builder, Fix rounds, Survey research</td><td>Copy +2, Juggling +2, Talking with me +2, Mild mistakes +1</td><td>Astra and Sol 6.1; Opus 5.5 and Sol 6.1; Sol 6.1 and Sonnet</td></tr><tr><td>Sonnet</td><td>Mid-size</td><td>Red test writer, Green builder, Fix rounds, Survey research</td><td>Juggling +1, Talking with me +1</td><td>Sol 6.1 and Sonnet</td></tr><tr><td>Terra</td><td>Mid-size</td><td>Survey research</td><td>none</td><td>Hydrogen and Terra</td></tr><tr><td>Hydrogen</td><td>Mid-size</td><td>Survey research</td><td>none</td><td>Hydrogen and Terra</td></tr><tr><td>Neon</td><td>Mid-size</td><td>Legibility read</td><td>Talking with me +1, Mild mistakes +1</td><td>Fable and Neon</td></tr><tr><td>Haiku</td><td>Small</td><td>Mechanical helper, Lookup research</td><td>none</td><td>Haiku and Luna</td></tr><tr><td>Luna</td><td>Small</td><td>Mechanical helper, Lookup research</td><td>none</td><td>Haiku and Luna</td></tr></table>

</details>

<table><tr><th colspan="1">Skills</th></tr><tr><td><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/roles.md">roles.md</a></i>)</td></tr></table>

<a id="a8e"></a>

#### A8.e · Which models I use most

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/models-usage-dark.svg"><img alt="A8.e · Which models I use most" src="docs/build-loop/models-usage-light.svg"></picture>

<p><b>Where my hours go.</b> The four models with the most agent hours over the last two weeks, month and three months, read from agentpace's run log each time the README is built. Sol carries most of the building and reviewing, because Codex has no 5-hour limit. Opus runs the most turns, short ones, as the orchestrator.</p>

<details><summary>My plans: weekly window per run</summary>

<table><tr><th>Provider and my plan</th><th>Model</th><th>Weekly window per run</th><th>How it is known</th><th>API price, blended $ per 1M tokens</th></tr><tr><td rowspan="4">Anthropic: $100 a month (Claude Max)</td><td>Opus</td><td>0.045%</td><td>measured: 261.1 points over 5848 runs</td><td>$2.94</td></tr><tr><td>Fable</td><td>0.082%</td><td>measured: 18.53 points over 226 runs</td><td>$5.74</td></tr><tr><td>Sonnet</td><td>0.11%</td><td>measured: 70.34 points over 626 runs</td><td>$1.47</td></tr><tr><td>Haiku</td><td>0.0019–0.0057%</td><td>estimated from AA's price (35 runs logged)</td><td>$0.077</td></tr><tr><td rowspan="3">OpenAI: $100 a month (ChatGPT, for Codex)</td><td>Sol (historical aggregate)</td><td>0.11%</td><td>measured: 332.96 points over 3027 runs</td><td>$1.47</td></tr><tr><td>Luna</td><td>0.0019–0.014%</td><td>estimated from AA's price (6 runs logged)</td><td>$0.077</td></tr><tr><td>Terra</td><td>no figure</td><td>estimated: no AA token figure</td><td>$1.74</td></tr><tr><td rowspan="2">Google: $20 a month (Google AI Pro, for Antigravity)</td><td>Neon</td><td>1%</td><td>estimated from AA's price (341 runs logged)</td><td>$2.21</td></tr><tr><td>Hydrogen</td><td>0.16–0.88%</td><td>estimated from AA's price (16 runs logged)</td><td>$1.1</td></tr></table>

</details>

<details><summary>Slopalytics figures behind the efficiency axes</summary>

<p><a href="https://slopalytics.com/">Slopalytics</a>, snapshot 2026-12-16T22:43Z. Fast scales linearly to the fastest listed effort. Cheap and Few tokens use 10 × ln(maximum / value) ÷ ln(maximum / minimum), across the listed efforts with data. Exact model and effort matches only. Missing effort metrics retain the previous Artificial Analysis figure; no other effort substitutes for them. Astra at high effort and Opus 5.6 have no exact-version rows or prior figures; all their efficiency metrics are missing.</p>

<table><tr><th>Model</th><th>Effort</th><th>Cost per task</th><th>Time per task</th><th>Tokens per task</th><th>Output speed</th></tr><tr><td>Opus 5.5</td><td>low</td><td>$0.9755</td><td>175.6 s</td><td>19,059.6</td><td>108.55 tok/s</td></tr><tr><td>Opus 5.5</td><td>high</td><td>$3.4647</td><td>542.0 s</td><td>60,071.0</td><td>110.82 tok/s</td></tr><tr><td>Fable</td><td>high</td><td>$9.0784</td><td>917.0 s</td><td>97,841.0</td><td>106.70 tok/s</td></tr><tr><td>Sonnet</td><td>low</td><td>$0.5113</td><td>151.2 s</td><td>20,856.4</td><td>137.97 tok/s</td></tr><tr><td>Sonnet</td><td>high</td><td>$1.6361</td><td>392.9 s</td><td>58,421.2</td><td>148.68 tok/s</td></tr><tr><td>Haiku</td><td>low</td><td>$0.1247</td><td>125.2 s</td><td>28,160.6</td><td>225.00 tok/s</td></tr><tr><td>Haiku</td><td>high</td><td>$0.6613</td><td>376.8 s</td><td>88,064.3</td><td>233.70 tok/s</td></tr><tr><td>Sol 6.1</td><td>low</td><td>$0.1731</td><td>121.5 s</td><td>5,838.0</td><td>48.04 tok/s</td></tr><tr><td>Sol 6.1</td><td>high</td><td>$0.6408</td><td>466.3 s</td><td>22,606.2</td><td>48.48 tok/s</td></tr><tr><td>Luna</td><td>low</td><td>$0.0056</td><td>26.5 s</td><td>3,295.9</td><td>124.44 tok/s</td></tr><tr><td>Luna</td><td>high</td><td>$0.0845</td><td>242.4 s</td><td>32,839.1</td><td>135.49 tok/s</td></tr><tr><td>Terra</td><td>low</td><td>not listed; prior chart figure retained</td><td>not listed; prior chart figure retained</td><td>not listed; prior chart figure retained</td><td>83.85 tok/s</td></tr><tr><td>Terra</td><td>high</td><td>not listed; prior chart figure retained</td><td>not listed; prior chart figure retained</td><td>not listed; prior chart figure retained</td><td>86.90 tok/s</td></tr><tr><td>Neon</td><td>medium</td><td>$1.9046</td><td>383.2 s</td><td>50,000.4</td><td>130.47 tok/s</td></tr><tr><td>Hydrogen</td><td>low</td><td>$0.3674</td><td>78.7 s</td><td>14,073.8</td><td>178.73 tok/s</td></tr><tr><td>Hydrogen</td><td>high</td><td>$1.8733</td><td>441.2 s</td><td>84,978.4</td><td>192.62 tok/s</td></tr><tr><td>Astra</td><td>high</td><td>not listed</td><td>not listed</td><td>not listed</td><td>not listed</td></tr><tr><td>Opus 5.6</td><td>low / high</td><td>not listed</td><td>not listed</td><td>not listed</td><td>not listed</td></tr></table>

</details>

<table><tr><th colspan="1">Skills</th></tr><tr><td><b><a href="skills/agentpace/SKILL.md">agentpace</a></b></td></tr></table>

</details>

</details>

### Model quirks

*[Model quirks](docs/model-quirks.md)* lists each model's habits that cost time or quality, what we do about each, and the evidence.

To catch build-process words, rollout state and spec ids before they leak into project files, test names or commits, **[phase-name-scan](skills/build-loop/scripts/phase-name-scan)** checks added/renamed paths, added comments and test names, and commit messages while ignoring ordinary code identifiers and UI strings ([reference](skills/build-loop/references/phase-name-scan.md)). Its three lists combine explicit floors and regexes with terms derived live from mstack:
- **Process words** are read from `skills/build-loop/SKILL.md` and `skills/build-loop/references/phases.md` (phase/step headings, stages and script names), `docs/lexicon.md` (Rituals and Build loop entries), and `skills/build-loop/scripts/review-ledger` (subcommand verbs parsed with Python `ast`). Ambiguous English words (`red`, `green`, `fix`, `pilot`, `phase`, `slice`, `round`, `checkpoint`) only trigger in phase/process framing. Allowed in commit messages.
- **Spec ids and agent names** cover general standalone shapes (`S\d+`, `N\d+`, `P\d+(\.\d+)?`, `Q-\d+`, `r\d+` / `(r3)`, `slice \d+`, `chunk [A-Z]`), model names from the explicit floor plus `docs/lexicon.md`, and per-project ids passed with `--spec <file>`.
- **Rollout state** flags text in comments, test names and numbered rollout paths (never commit messages) that describes how far a change has got rather than what the code does: change-label `trial`/`experiment`, `<Screen> only` scoping, `adapted from <sha>`, bare commit SHAs, `(owner, <date>)` attributions, release-state `upstream`, unquoted `for now`, rollout `not yet`, `until … lands/ships/merges`, and non-passive `used to …` history narration.

Two repo-level overrides keep project vocabulary clean: any word defined in the scanned repo's own lexicon (`docs/lexicon.md`, `LEXICON.md` or `lexicon.md`) is allowed automatically, and `.phase-name-scan` at the repo root lists extra project words (one per line, `#` comments), alongside `--allow <regex>` and inline `phase-name-scan: allow <reason>` markers.

### What I measure, and what I watch others notice

Two budgets bound this work, and one measure says whether it was worth it. Money is tokens, counted against each provider's usage windows by *[vigil](docs/tools/vigil.md)*, plus cloud sandbox hours. Attention is the turns and minutes a feature takes from me. Quality is what the scored review rounds in review-ledger report. [agentpace](https://github.com/mikenrafter/agentpace) times every agent run, which is where the agent-time dots in the build loop come from, and each slice records its size and review rounds so its size limits can be tuned from evidence. Two regular runs turn all of this into something I can read.

A **[retro](skills/retro/SKILL.md)** reads my recent agent sessions and review ledgers, and estimates what each decision cost. The first one covered ten days and about a dozen projects, and its costliest finding was my own habit: adding acceptance criteria after a build had started. Why I put myself through it is in [Friction on purpose](#friction-on-purpose-retros-and-friction-bots). Each retro also checks every diagram and explainer here against what really happens, and rebuilds the agent times. The **[practice watch](skills/practice-watch/SKILL.md)** runs every Friday. It collects what the engineers I learn from have published, compares it with these skills, and says what, if anything, I should change.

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

<table>
<tr><th>Area</th><th>Person</th><th>Why I follow them</th></tr>
<tr><td rowspan="4">Design and structure</td><td><a href="https://github.com/johnousterhout">[John Ousterhout](https://github.com/johnousterhout)</a></td><td>A Philosophy of Software Design: deep modules, comments as interface design</td></tr>
<tr><td><a href="https://github.com/KentBeck">[Kent Beck](https://github.com/KentBeck)</a></td><td>Tidy First?: structure and behaviour changes kept apart; augmented coding</td></tr>
<tr><td>Barry M. O'Reilly</td><td>Residuality theory: stressors, attractors, residues</td></tr>
<tr><td><a href="https://github.com/girba">[Tudor Gîrba](https://github.com/girba)</a></td><td>Moldable development and Glamorous Toolkit</td></tr>
<tr><td rowspan="3">Verification</td><td><a href="https://github.com/unclebob">[Robert C. Martin](https://github.com/unclebob)</a></td><td>Quality gates for agents: mutation testing, CRAP scores</td></tr>
<tr><td><a href="https://github.com/poteto">[Lauren Tan (poteto)](https://github.com/poteto)</a></td><td>Verification skills and a decision trail for agents at Cursor</td></tr>
<tr><td><a href="https://github.com/hwayne">[Hillel Wayne](https://github.com/hwayne)</a></td><td>Formal methods and specification</td></tr>
<tr><td rowspan="4">Working with agents</td><td><a href="https://github.com/mattpocock">Matt Pocock</a></td><td>His agent skills: grilling, glossary, decision records, retros, labelled pull requests</td></tr>
<tr><td><a href="https://github.com/t3dotgg">[Theo Browne](https://github.com/t3dotgg)</a></td><td>His agent stack and steady commentary on AI tooling</td></tr>
<tr><td><a href="https://github.com/dexhorthy">[Dex Horthy](https://github.com/dexhorthy)</a></td><td>Context engineering; research, plan, implement</td></tr>
<tr><td><a href="https://github.com/mitsuhiko">[Armin Ronacher](https://github.com/mitsuhiko)</a></td><td>Essays and experiments on agentic coding; Rust and Python tooling</td></tr>
</table>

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

<table>
<tr><th>If you want to</th><th>Use these together</th></tr>
<tr><td rowspan="5">Build a feature with agents, from first question to merged code</td><td><b><a href="skills/question-everything/SKILL.md">question-everything</a></b>: challenge the request before a spec is written</td></tr>
<tr><td><b><a href="skills/workset-walkthrough/SKILL.md">workset-walkthrough</a></b>: walk a large request one question at a time, so different pictures of the work surface early</td></tr>
<tr><td><b><a href="skills/build-loop/SKILL.md">build-loop</a></b>: red, green and review rounds, slice by slice, to a merge</td></tr>
<tr><td><b><a href="skills/cyber-build-loop/SKILL.md">cyber-build-loop</a></b>: the same loop for clean-room reverse engineering</td></tr>
<tr><td><b><a href="skills/test-quality/SKILL.md">test-quality</a></b>: tests that prove what they claim</td></tr>
<tr><td rowspan="3">Work with any agent on my terms</td><td><b><a href="skills/well-behaved/SKILL.md">well-behaved</a></b>: apply these workflows from Codex</td></tr>
<tr><td><b><a href="skills/asking-for-secrets/SKILL.md">asking-for-secrets</a></b>: ask for credentials without them landing in a transcript</td></tr>
<tr><td><b><a href="skills/handling-ambiguous-work/SKILL.md">handling-ambiguous-work</a></b>: recover a thread after a provider error</td></tr>
<tr><td rowspan="3">Stop agents guessing, and learn from each week</td><td><b><a href="skills/legible-cores/SKILL.md">legible-cores</a></b>: replace a repeated guess with a program that measures</td></tr>
<tr><td><b><a href="skills/retro/SKILL.md">retro</a></b>: find what let review findings through, and fix the environment</td></tr>
<tr><td><b><a href="skills/practice-watch/SKILL.md">practice-watch</a></b>: follow what the practitioners I trust publish</td></tr>
<tr><td rowspan="3">Review a design and ship it in small pieces</td><td><b><a href="skills/technical-excellence/SKILL.md">technical-excellence</a></b>: judge abstractions, names and comments</td></tr>
<tr><td><b><a href="skills/deliberate-changes/SKILL.md">deliberate-changes</a></b>: let go of code kept only because it exists</td></tr>
<tr><td><b><a href="skills/pr-stacks/SKILL.md">pr-stacks</a></b>: split work into small PRs a person can review</td></tr>
<tr><td rowspan="3">Make a lesson stick so it never comes back</td><td><b><a href="skills/ratchets/SKILL.md">ratchets</a></b>: make a fixed mistake impossible to repeat</td></tr>
<tr><td><b><a href="skills/adaptive-hardening/SKILL.md">adaptive-hardening</a></b>: spend spare budget on audits</td></tr>
<tr><td><b><a href="skills/comment-audit/SKILL.md">comment-audit</a></b>: cut comments that hide workarounds</td></tr>
<tr><td rowspan="3">Write for people</td><td><b><a href="skills/plain-writing/SKILL.md">plain-writing</a></b>: plain sentences</td></tr>
<tr><td><b><a href="skills/unslop/SKILL.md">unslop</a></b>: strip patterns that read as machine-written</td></tr>
<tr><td><b><a href="skills/writing-copy/SKILL.md">writing-copy</a></b>: rules for anything a reader outside the session sees</td></tr>
<tr><td rowspan="3">Publish without leaking or overstepping</td><td><b><a href="skills/readme/SKILL.md">readme</a></b>: the house style for READMEs</td></tr>
<tr><td><b><a href="skills/publishing-scrub/SKILL.md">publishing-scrub</a></b>: remove private details before a push</td></tr>
<tr><td><b><a href="skills/no-unsolicited-upstream/SKILL.md">no-unsolicited-upstream</a></b>: never reach outside my own accounts unasked</td></tr>
<tr><td rowspan="2">Wait for long work without burning budget</td><td><b><a href="skills/vigil/SKILL.md">vigil</a></b>: keep a session open while work runs elsewhere</td></tr>
<tr><td><b><a href="skills/manual-keepalive/SKILL.md">manual-keepalive</a></b>: the fallback when vigil is down</td></tr>
<tr><td rowspan="4">Run builds on my hosts</td><td><b><a href="skills/boat/SKILL.md">boat</a></b>: remote x86 builds and tests</td></tr>
<tr><td><b><a href="skills/low-ram-hosts/SKILL.md">low-ram-hosts</a></b>: keep memory-heavy commands off my 8 GB machines</td></tr>
<tr><td><b><a href="skills/capable-hosts/SKILL.md">capable-hosts</a></b>: decide what may run locally</td></tr>
<tr><td><b><a href="skills/iterating-with-nix/SKILL.md">iterating-with-nix</a></b>: iterate on Nix builds and flake inputs</td></tr>
</table>

<details><summary><b>The other skills, and how to install one</b></summary>

The rest are single tools for my setup: **[scout-module-locks](skills/scout-module-locks/SKILL.md)**, **[tea](skills/tea/SKILL.md)**, **[tailcook](skills/tailcook/SKILL.md)**, **[github-stars](skills/github-stars/SKILL.md)**, **[android-dev-forks](skills/android-dev-forks/SKILL.md)** and **[vidin](skills/vidin/SKILL.md)** (reading screen recordings).

Copy a whole skill directory when you install one; `build-loop` needs its `references/` and `scripts/`, and the companion skills a skill names must be installed too. Installation paths and tool names vary by agent. The host and tool skills describe my environment, and reading them does not install those tools.

</details>

## Limits

The research covers one person on one host. Nothing in it measures escaped defects, production impact or what I learned. The *[Test Quest (tq)](docs/tools/testquest.md)* precision numbers come from a model judging samples of findings, not from people. Several habits above are pilots, and their status says so.

## Workflows

*[workflows/build-loop](workflows/build-loop/factory.yaml)* writes the build loop as a Factory in Warp's [Open Factory Spec](https://github.com/warpdotdev/open-factory-spec) 0.2.0: one stage per phase, a worker per role, and each point where the loop waits for me. It is a trial. The skill stays the source of truth, every stage points at the section it follows, and `bin/tests/test_factory.py` fails when the two drift apart or the file stops matching the spec's schemas.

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
