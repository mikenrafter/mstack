# mstack

The skills, helper scripts and research I use to work with coding agents.

mstack is the source for my agent skills and global instructions. The skills are written for my own tools, hosts and habits, so adapt them before you use them. The research keeps dated observations and grades every claim from A (a controlled study) to D (opinion); start with a skill you need, or with the *[research index](research/00-index.md)* for the evidence and its limits. The original 2026-11-12 snapshot is the v0.1.0 release. Agents working in this repository should read *[AGENTS.md](AGENTS.md)* instead of this page.

## How I work with agents

People call agent work more art than science. I read that as science nobody has worked out yet, so I keep measuring. Rubisco ([@thedocruby](https://github.com/thedocruby)) put it better:

> Works of art exist as specific examples from a definable probability space which is dependent on the medium! [...] because it's "artistic", it's unfashionable to make a well-defined workspace for stuff like this.

Four ideas run through everything here. **Polymathy**: I read widely, in education technology, psychology, system design, complexity theory, dynamical systems and systems thinking, because the useful idea often comes from another field. **Combinatorial, dialectical understanding**: ideas from those fields get combined and argued against each other until they fit, or one gives way. **Legibility** ([A0](#a0)): make the state of things visible, to agents and to me. **Mastery** ([A0.3](#a0), [A1.2](#a1), [A5](#a5)): own the code I write and the code agents write for me, and keep seeking it in everything else I do. The reading behind all four is in *[Influences](docs/influences.md)*.

<details><summary><h2 id="ethos">Ethos: the ideas under the loop</h2></summary>

Everything in the loop rests on one idea: give agents, and me, a solid core that shows where things stand, and keep inference for the edge.

<p align="center"><img src="docs/legible-cores.svg" width="560" alt="Three nested rings: a deterministic core in the middle, judgement around it, the chaos of reality outside"></p>

| Ring | What it does |
|---|---|
| Core: a clock, a ledger, a test, a measurement | Shows the agent, or me, where things stand. Fast and exact. |
| Judgement: the agent, or me | Reads the core and decides. This is where inference earns its cost. |
| Reality: users, hardware, other people | Surprises us, and each surprise feeds back into a better core. |

In the diagrams, the cores sit in the Tools lane: agentpace for time, vigil for waiting, usagewindow for budget, the review log for scores, and Test Quest for whether a test proves anything. Each started as something agents kept guessing at; [A9](#a9) lists them all with their write-ups. When a guess is big enough to build a company on, the **[legible-cores](skills/legible-cores/SKILL.md)** skill has the agent raise it with me as one card.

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

So some of my tools add friction on purpose. Good friction makes me learn; bad friction is repetition that teaches nothing ([Building Pi](https://newsletter.pragmaticengineer.com/p/building-pi-and-what-makes-self-modifying)). AI removes both easily, so I try to remove only the bad kind. The review check ([A5.2](#a5)) asks me ten questions about a change before I can call it mine, and the mock-up stage makes me say what I want before anything is built.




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

<table><tr><th colspan="4">Skills</th></tr><tr><td><b><a href="skills/workset-walkthrough/SKILL.md">workset-walkthrough</a></b></td><td><b><a href="skills/writing-copy/SKILL.md">writing-copy</a></b></td><td colspan="2"></td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●●○</td><td>agent time ●○○</td><td>cost ●○○</td><td>quality it buys ●●○</td></tr></table>

<a id="a1c"></a>

#### A1.c · How a mock-up gets made

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a1c-dark.svg"><img alt="A1.c · How a mock-up gets made" src="docs/build-loop/a1c-light.svg"></picture>

<p><b>One file per version.</b> I ask in a <i><a href="https://github.com/pingdotgg/t3code">T3 Code</a></i> thread, with an idea, a note or a sketch. The orchestrator writes the mock-up itself as one self-contained HTML file, a new file for each version, and the <i><a href="tools/mockup-host/README.md">mock-up kit</a></i> <span class="grey" title="grey area: a program plus judgement">◐</span> opens it as a launcher inside the same thread. The orchestrator never hands a mock-up to another agent, because the picture is where my intent and its understanding meet.</p><p><b>Notes on the page.</b> I pin notes to any element, at phone width or wide. Neon reads the same version at the same time, for legibility only. The kit sends my notes back as model context, halfway through a long page or when I press Done, so the next version starts while I keep reading. Nothing is copied, pasted or described from memory.</p><p><b>Why it is fast.</b> Before the kit, each round meant a screenshot, a chat message describing where the problem was, and a guess at which box I meant. Now a note names its element, its version and the width I saw it at. A loop that took an evening of back-and-forth takes a handful of versions in an hour.</p>

<ul><li>⏱ <b>Time.</b> Notes reach the orchestrator as context, pinned to the element they are about, so nothing is retyped or described from memory.</li><li>🧠 <b>Clarity.</b> A note is pinned to the element it is about, so the orchestrator never guesses which box I meant.</li><li>🧭 <b>Direction.</b> One file per version keeps every earlier picture, so a reversal costs a click, not a redraw.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/ui.md">ui.md</a></i>)</td><td><b><a href="skills/writing-copy/SKILL.md">writing-copy</a></b></td><td colspan="2"></td></tr><tr><th colspan="4">Tools</th></tr><tr><td><i><a href="https://github.com/pingdotgg/t3code">T3 Code</a></i></td><td><i><a href="tools/mockup-host/README.md">mock-up kit</a></i> <span title="grey area: a program plus judgement">◐</span></td><td colspan="2"></td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●●●</td><td>agent time ●○○</td><td>cost ●○○</td><td>quality it buys ●●●</td></tr></table>

<a id="a1b"></a>

#### A1.b · Running a stage

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a1b-dark.svg"><img alt="A1.b · Running a stage" src="docs/build-loop/a1b-light.svg"></picture>

<p><b>Starting runs.</b> The plan names a stage: a <b>pilot</b>, structural work, or <b>hardening</b>. The orchestrator starts the agents for it, and each run becomes one item on a vigil hold. vigil keeps the session open and wakes the orchestrator when a run ends, so nothing waits on a person polling. vigil usage reports how much of each usage window is left, which decides who can be started next.</p><p><b>Steering and shipping.</b> About five minutes into each run the orchestrator checks it and steers. When the stage is done it ships it: a pilot goes to me to try, anything else becomes a PR or a release. I sign off and pick the next stage. Meanwhile my time is free: I can work with the orchestrator, step away, or answer inbox questions when I like.</p>

<ul><li>💰 <b>Tokens.</b> vigil holds the session while runs work, so the cache stays warm and nobody polls.</li><li>💰 <b>Tokens.</b> Usage readings decide who can be started next.</li><li>🧭 <b>Direction.</b> A check five minutes in catches a wrong turn before it costs a whole run.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td><b><a href="skills/build-loop/SKILL.md">build-loop</a></b></td><td><b><a href="skills/vigil/SKILL.md">vigil</a></b></td><td><b><a href="skills/agentpace/SKILL.md">agentpace</a></b></td><td colspan="1"></td></tr><tr><th colspan="4">Tools</th></tr><tr><td><i><a href="docs/tools/vigil.md">vigil</a></i> <span title="legible core">◎</span></td><td colspan="3"></td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●○○</td><td>cost ●●○</td><td>quality it buys ●●○</td></tr></table>

</details>

<details><summary><h3 id="a2">A2 · Pilot</h3></summary>

<a id="a2a"></a>

#### A2.a · Pilot tests and the first build

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a2a-dark.svg"><img alt="A2.a · Pilot tests and the first build" src="docs/build-loop/a2a-light.svg"></picture>

<p><b>Agreeing the scores.</b> A <b>pilot</b> tries an idea on a few cases before committing to it. I agree three or four scores with the orchestrator, and review-ledger records them. Red writes the tests: normal ones first, then hidden ones (A3.a explains both).</p><p><b>Checking the tests.</b> The same two checks as in structural work ask whether each test fails for the reason it claims: Test Quest mechanically, the orchestrator by reading the failure. Then green builds behind a flag while the <b>spec gate</b> tries <b>fake code</b> against the tests. Only targeted tests run, so I can try an iteration build as soon as they pass.</p>

<ul><li>🛡 <b>Quality.</b> A test that fails for the wrong reason proves nothing.</li><li>🛡 <b>Quality.</b> Fake code that passes the tests shows a missing test.</li><li>⏱ <b>Time.</b> Only targeted tests run, so I can try a build sooner.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/scoping.md">scoping.md</a></i>)</td><td><b><a href="skills/test-quality/SKILL.md">test-quality</a></b></td><td><b><a href="skills/question-everything/SKILL.md">question-everything</a></b></td><td colspan="1"></td></tr><tr><th colspan="4">Tools</th></tr><tr><td><i><a href="docs/tools/review-ledger.md">review-ledger</a></i> <span title="grey area: a program plus judgement">◐</span></td><td><i><a href="docs/tools/testquest.md">Test Quest</a></i> <span title="legible core">◎</span></td><td><i><a href="skills/build-loop/references/holdouts.md">holdout</a></i></td><td colspan="1"></td></tr><tr><th colspan="4">Influences</th></tr><tr><td colspan="4"><a href="https://github.com/danluu">Dan Luu</a>, and his <a href="https://danluu.com/agentic-testing/">How well do agents use test and verification techniques?</a>, on why agents need their tests checked</td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●●○</td><td>agent time ●●○</td><td>cost ●●○</td><td>quality it buys ●●○</td></tr></table>

<a id="a2b"></a>

#### A2.b · Pilot reviews and your go-ahead

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a2b-dark.svg"><img alt="A2.b · Pilot reviews and your go-ahead" src="docs/build-loop/a2b-light.svg"></picture>

<p><b>Reviews.</b> My feedback from trying it starts the reviews. Round 1 goes to a model bundle different from the one that wrote the code. Round 2 always goes to Fable, even when round 1 passed, because a pilot is where a wrong direction is cheapest to drop. Findings outside the agreed scores are held for later (A4.d).</p><p><b>Finishing a pilot.</b> When the scores are met and I approve, a stability check picks a few small fixes and the pilot is done. If not, the orchestrator steps back and asks Fable what to change. Going structural is my decision.</p>

<ul><li>🧭 <b>Direction.</b> Fable always reviews a pilot, because a wrong direction is cheapest to drop here.</li><li>⏱ <b>Time.</b> Findings outside the agreed scores wait, so the pilot stays small.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/review.md">review.md</a></i>)</td><td><b><a href="skills/technical-excellence/SKILL.md">technical-excellence</a></b></td><td colspan="2"></td></tr><tr><th colspan="4">Tools</th></tr><tr><td><i><a href="docs/tools/review-ledger.md">review-ledger</a></i> <span title="grey area: a program plus judgement">◐</span></td><td><i><a href="skills/build-loop/references/nitpicks.md">nitpick vault</a></i></td><td colspan="2"></td></tr><tr><th colspan="4">Influences</th></tr><tr><td colspan="4"><a href="https://github.com/t3dotgg">Theo Browne</a>, whose review council shows scores rising over rounds</td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●●○</td><td>agent time ●○○</td><td>cost ●●○</td><td>quality it buys ●●○</td></tr></table>

</details>

<details><summary><h3 id="a3">A3 · Structural slice loop</h3></summary>

<a id="a3-overview"></a>

#### A3 overview · Three threads at once

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a3-overview-dark.svg"><img alt="A3 overview · Three threads at once" src="docs/build-loop/a3-overview-light.svg"></picture>

<p><b>Three threads.</b> Red, green and the reviewers run at the same time. Red keeps one thread for the whole feature and writes <b>slice</b> after slice. Green keeps its own thread and builds each slice once red's tests are proven. Nobody polls: vigil wakes green when a slice's tests are ready, and wakes the orchestrator when green finishes a slice. The orchestrator then hands green the next slice, lets red go on if it was waiting, and after every three built slices starts reviewers in new sessions on those three while red and green keep going. A review that says the slices need work comes back to green as a fix round.</p><p><b>Pacing.</b> Red may run at most two slices ahead of green. Here green is still building slice N+1 when red finishes N+2, so writing N+3 would put red three ahead. Red waits instead, and spends the wait writing tests from code green has already finished (A3.d). When green finishes N+1, vigil wakes the orchestrator, which lets red go on. The limit exists because tests written long before their code know less about what will turn out to be hard.</p><p><b>What follows.</b> A3.a to A3.d follow one slice: red writes and proves it, green builds it, its <b>hidden tests</b> run, and red uses its wait.</p>

<ul><li>💰 <b>Tokens.</b> Red and green each keep one thread, so the context they built is reused.</li><li>🛡 <b>Quality.</b> Red's waiting time goes into tests from the finished code.</li><li>⏱ <b>Time.</b> A small slice is quick to test and quick to triage when it fails; a large change takes far longer to pin down, so slicing keeps each agent close to its last known-good state and closer to true test-driven development.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/slices.md">slices.md</a></i>, <i><a href="skills/build-loop/references/threads.md">threads.md</a></i>)</td><td colspan="3"></td></tr><tr><th colspan="4">Tools</th></tr><tr><td><i><a href="docs/tools/vigil.md">vigil</a></i> <span title="legible core">◎</span></td><td colspan="3"></td></tr><tr><th colspan="4">Influences</th></tr><tr><td colspan="4"><a href="https://github.com/danluu">Dan Luu</a> and <a href="https://github.com/yosefk">Yossi Kreinin</a> on why tests written far ahead miss the hard cases</td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●●●</td><td>cost ●●●</td><td>quality it buys ●●●</td></tr></table>

<a id="a3a"></a>

#### A3.a · Red writes and proves a slice

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a3a-dark.svg"><img alt="A3.a · Red writes and proves a slice" src="docs/build-loop/a3a-light.svg"></picture>

<p><b>Slices.</b> Once I say "go wide", the structural stage builds the feature in slices. A slice is 3 to 8 normal tests and 2 to 4 hidden ones for one small piece of behaviour, covering 2 to 5 methods, which may sit in different modules. A slice may cover more methods only when they all sit in one module. The band is a trial: each slice records its size, its kind of complexity, the model versions and the <b>review rounds</b> it took, and a retro proposes a new band from that. Red writes two kinds of tests for it. Normal tests, with small <b>planted bugs</b> they must catch, go in the checkout, and green will see them. <b>Hidden tests</b> check the same behaviour but stay out of the checkout, so green can't write code that only satisfies the tests it read.</p><p><b>Proving the tests.</b> A failing test proves nothing unless it fails for the reason it claims. Two checks share that job, grouped in the box: Test Quest checks it mechanically, and the orchestrator reads the failure. Then a fresh model on the <b>spec gate</b>, given only the tests, tries to pass them with <b>fake code</b>. If fake code passes, the tests have gaps and go back to red. Last, red writes the hidden tests and seals them. The seal is encryption, but it isn't a security boundary. It only stops an agent from reading them by accident.</p>

<ul><li>🛡 <b>Quality.</b> Fake code that passes shows a gap in the tests.</li><li>🛡 <b>Quality.</b> Tests green never sees keep it from fitting the code to the tests it read.</li><li>🛡 <b>Quality.</b> The seal stops an agent from reading the hidden tests by accident.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/slices.md">slices.md</a></i>, <i><a href="skills/build-loop/references/holdouts.md">holdouts.md</a></i>)</td><td><b><a href="skills/test-quality/SKILL.md">test-quality</a></b></td><td colspan="2"></td></tr><tr><th colspan="4">Tools</th></tr><tr><td><i><a href="docs/tools/testquest.md">Test Quest</a></i> <span title="legible core">◎</span></td><td><i><a href="skills/build-loop/references/holdouts.md">holdout</a></i></td><td colspan="2"></td></tr><tr><th colspan="4">Influences</th></tr><tr><td colspan="4"><a href="https://github.com/danluu">Dan Luu</a>, and his <a href="https://danluu.com/agentic-testing/">How well do agents use test and verification techniques?</a>, on why agents need a checker like Test Quest; <a href="https://github.com/stuartsul">Sul</a> and <a href="https://cs.stanford.edu/people/chrismre/">Ré</a>, for whom trust moves to the spec</td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●●○</td><td>cost ●●○</td><td>quality it buys ●●●</td></tr></table>

<a id="a3b"></a>

#### A3.b · Green builds the slice

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a3b-dark.svg"><img alt="A3.b · Green builds the slice" src="docs/build-loop/a3b-light.svg"></picture>

<p><b>Building.</b> Green, a different model, builds against tests it did not write, so the code can't simply agree with the tests' blind spots. About five minutes in, the orchestrator reads 1 to 5 of the files green touched and asks 2 or 3 questions, early enough to catch a wrong direction before it costs a <b>slice</b>.</p><p><b>Referees.</b> Programs referee the handoff. A screen change is compared with the signed-off mock-up in screenshot pairs. Test Quest passes the code only when every planted bug is caught. Then the <b>hidden tests</b> are unsealed into a scratch folder, run, and deleted again.</p>

<ul><li>🧭 <b>Direction.</b> Five minutes in is early enough that little work is sunk.</li><li>🛡 <b>Quality.</b> A screen is checked against the mock-up in pictures, not prose.</li><li>🛡 <b>Quality.</b> Planted bugs prove the tests can catch a real mistake.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/slices.md">slices.md</a></i>, <i><a href="skills/build-loop/references/ui.md">ui.md</a></i>)</td><td><b><a href="skills/test-quality/SKILL.md">test-quality</a></b></td><td><b><a href="skills/ratchets/SKILL.md">ratchets</a></b></td><td colspan="1"></td></tr><tr><th colspan="4">Tools</th></tr><tr><td><i><a href="docs/tools/testquest.md">Test Quest</a></i> <span title="legible core">◎</span></td><td><i><a href="docs/tools/look-check.md">look check</a></i> <span title="grey area: a program plus judgement">◐</span></td><td><i><a href="skills/build-loop/references/holdouts.md">holdout</a></i></td><td colspan="1"></td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●●○</td><td>cost ●●○</td><td>quality it buys ●●●</td></tr></table>

<a id="a3c"></a>

#### A3.c · Hidden tests run, then join the suite

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a3c-dark.svg"><img alt="A3.c · Hidden tests run, then join the suite" src="docs/build-loop/a3c-light.svg"></picture>

<p><b>When a hidden test fails.</b> If a hidden test fails, green hears what failed, never the test itself, and gets two tries. After that the orchestrator decides from the required score for that area.</p><p><b>Guidance or release.</b> For an area that must score 9 or more, the <b>hidden tests</b> never reach green: the orchestrator gives guidance, and if that isn't enough the <b>slice</b> stays blocked with the reason recorded. Below 9 it has a second option, release. Release unseals the failing hidden tests into the checkout as normal tests, so green can read exactly what they check. The slice loses those tests as a blind check, which is a fair trade only where the bar is lower.</p><p><b>Release.</b> When every hidden test passes, all of them become normal tests in the slice's commit, and review sees them like any other test. The sealed file stays as a record of what was held back. vigil marks the slice done and wakes whoever waits on it.</p>

<ul><li>🛡 <b>Quality.</b> Green hears what failed, never the hidden test, so the test stays useful.</li><li>🧠 <b>Clarity.</b> Released tests join the suite, where reviewers and I can read them.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/holdouts.md">holdouts.md</a></i>)</td><td><b><a href="skills/test-quality/SKILL.md">test-quality</a></b></td><td colspan="2"></td></tr><tr><th colspan="4">Tools</th></tr><tr><td><i><a href="skills/build-loop/references/holdouts.md">holdout</a></i></td><td><i><a href="docs/tools/vigil.md">vigil</a></i> <span title="legible core">◎</span></td><td colspan="2"></td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●●○</td><td>cost ●○○</td><td>quality it buys ●●●</td></tr></table>

<a id="a3d"></a>

#### A3.d · Pacing and review cadence

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a3d-dark.svg"><img alt="A3.d · Pacing and review cadence" src="docs/build-loop/a3d-light.svg"></picture>

<p><b>Two slices ahead.</b> Red stays at most two slices ahead, because tests written long before the code tend to know less about what challenges will emerge (Dan Luu, Yossi Kreinin). While it waits, it reads finished slices and adds tests from the code, the white-box tests, in their own commits so they never block green.</p><p><b>Why white-box tests find gaps.</b> White-box tests find gaps because their writer can see what the code actually does: the early return, the boundary off by one, the cache that never empties. A test written from the spec can't aim at branches it doesn't know exist.</p><p><b>Review cadence.</b> Every three slices the orchestrator starts a <b>review round</b> (A4). Meanwhile I'm free: I can work with the orchestrator, step away, or answer questions in the inbox when I like.</p>

<ul><li>🛡 <b>Quality.</b> Tests written far ahead of the code know less about what will be hard.</li><li>💰 <b>Tokens.</b> One review round per three slices costs less than one per slice.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/slices.md">slices.md</a></i>)</td><td><b><a href="skills/test-quality/SKILL.md">test-quality</a></b></td><td colspan="2"></td></tr><tr><th colspan="4">Tools</th></tr><tr><td><i><a href="docs/tools/vigil.md">vigil</a></i> <span title="legible core">◎</span></td><td><i><a href="docs/tools/review-ledger.md">review-ledger</a></i> <span title="grey area: a program plus judgement">◐</span></td><td colspan="2"></td></tr><tr><th colspan="4">Influences</th></tr><tr><td colspan="4"><a href="https://github.com/danluu">Dan Luu</a>, <a href="https://github.com/yosefk">Yossi Kreinin</a></td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●●○</td><td>cost ●●○</td><td>quality it buys ●●○</td></tr></table>

</details>

<details><summary><h3 id="a4">A4 · Review ladder</h3></summary>

<a id="a4a"></a>

#### A4.a · One review round

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a4a-dark.svg"><img alt="A4.a · One review round" src="docs/build-loop/a4a-light.svg"></picture>

<p><b>A round.</b> Every round works the same way. A reviewer in a new session gets the brief, the commit and the review log, and scores each area. review-ledger records the scores. The orchestrator challenges the review once (Fable's, twice), because a reviewer's first pass mixes real findings with noise. If every score is high enough the round passes; if not, it goes to a fixer.</p>

<ul><li>🛡 <b>Quality.</b> A challenge separates real findings from noise before anyone fixes them. This matters most with cheaper models, which raise more noise.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/review.md">review.md</a></i>, <i><a href="skills/build-loop/references/bars.md">bars.md</a></i>)</td><td><b><a href="skills/technical-excellence/SKILL.md">technical-excellence</a></b></td><td colspan="2"></td></tr><tr><th colspan="4">Tools</th></tr><tr><td><i><a href="docs/tools/review-ledger.md">review-ledger</a></i> <span title="grey area: a program plus judgement">◐</span></td><td colspan="3"></td></tr><tr><th colspan="4">Influences</th></tr><tr><td colspan="4"><a href="https://github.com/t3dotgg">Theo Browne</a> on review scores; <a href="https://www.fire.org/about-us/our-team/john-coleman">John Coleman</a> on assigned stances in deliberation; <a href="https://github.com/apenwarr">Avery Pennarun</a>: a comment that keeps coming back should become a check</td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●●○</td><td>cost ●●○</td><td>quality it buys ●●●</td></tr></table>

<a id="a4b"></a>

#### A4.b · The ladder across rounds

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a4b-dark.svg"><img alt="A4.b · The ladder across rounds" src="docs/build-loop/a4b-light.svg"></picture>

<p><b>Alternating reviewers.</b> Rounds alternate between reviewer bundles so no model reviews its own blind spots twice. Each short round goes to a fixer in a new session, and the next round reviews the new commit. Round 3 is Fable's: it decides whether the work can ship.</p><p><b>Stepping back.</b> If round 3 is still short, the approach itself is suspect. The orchestrator steps back and asks Fable what to change, and I decide whether the new approach changes scope. Rounds 4 and 5 review the rebuild. Five rounds still short is stuck, and comes to me.</p>

<ul><li>🛡 <b>Quality.</b> Alternating reviewers means each model's blind spots get a different reader.</li><li>🧭 <b>Direction.</b> A third short round means the approach is suspect, not just the code.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/review-v2.md">review-v2.md</a></i>)</td><td><b><a href="skills/deliberate-changes/SKILL.md">deliberate-changes</a></b></td><td colspan="2"></td></tr><tr><th colspan="4">Tools</th></tr><tr><td><i><a href="docs/tools/review-ledger.md">review-ledger</a></i> <span title="grey area: a program plus judgement">◐</span></td><td colspan="3"></td></tr><tr><th colspan="4">Influences</th></tr><tr><td colspan="4"><a href="https://alignment.anthropic.com/2025/bumpers/">Anthropic</a>'s "many independent catches" (defense in depth)</td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●●○</td><td>agent time ●●○</td><td>cost ●●●</td><td>quality it buys ●●●</td></tr></table>

<a id="a4c"></a>

#### A4.c · Checkpoint and second opinion

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a4c-dark.svg"><img alt="A4.c · Checkpoint and second opinion" src="docs/build-loop/a4c-light.svg"></picture>

<p><b>Second opinion.</b> A pass in round 1 or 2 is suspiciously easy, so a fresh model gives a second opinion first: Opus, or Sol when Claude's budget is low. A pass from round 3 on has already been argued over, so it skips that.</p><p><b>Stability check.</b> Either way the stability check picks at most two small fixes from the held list (A4.d) and fixes them without another round. Then I sign off.</p>

<ul><li>🛡 <b>Quality.</b> An easy early pass gets a fresh second look.</li><li>💰 <b>Tokens.</b> Up to two small fixes go in without paying for another round.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/review.md">review.md</a></i>, <i><a href="skills/build-loop/references/nitpicks.md">nitpicks.md</a></i>)</td><td colspan="3"></td></tr><tr><th colspan="4">Tools</th></tr><tr><td><i><a href="docs/tools/review-ledger.md">review-ledger</a></i> <span title="grey area: a program plus judgement">◐</span></td><td colspan="3"></td></tr><tr><th colspan="4">Influences</th></tr><tr><td colspan="4"><a href="https://github.com/t3dotgg">Theo Browne</a>, via Anthropic's review telemetry: about 1.3 rounds to pass</td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●○○</td><td>cost ●○○</td><td>quality it buys ●●○</td></tr></table>

<a id="a4d"></a>

#### A4.d · Where a finding goes

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a4d-dark.svg"><img alt="A4.d · Where a finding goes" src="docs/build-loop/a4d-light.svg"></picture>

<p><b>Sorting.</b> Every finding from every round is sorted before anyone fixes it. Only a finding needed to pass this round is fixed now. A pre-existing problem goes on the follow-up list, outside this PR. A finding with no real-world case is held for <b>hardening</b>, with the audit list. A small fix is held while bigger issues are open, so small fixes never crowd out the work that decides whether the change ships.</p><p><b>Picking small fixes.</b> After a passing round 3 (round 2 in a <b>pilot</b>), Fable picks from the held small fixes. The orchestrator fixes up to two of them without another <b>review round</b>. The rest stay listed.</p>

<ul><li>🧠 <b>Clarity.</b> Pre-existing problems stay out of the PR, so the PR reads as one change.</li><li>🧭 <b>Direction.</b> Small fixes wait while the issues that decide shipping are open.</li><li>💰 <b>Tokens.</b> Two small fixes without a new round saves a whole review.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/nitpicks.md">nitpicks.md</a></i>)</td><td><b><a href="skills/comment-audit/SKILL.md">comment-audit</a></b></td><td><b><a href="skills/retro/SKILL.md">retro</a></b></td><td colspan="1"></td></tr><tr><th colspan="4">Tools</th></tr><tr><td><i><a href="docs/tools/review-ledger.md">review-ledger</a></i> <span title="grey area: a program plus judgement">◐</span></td><td><i><a href="skills/build-loop/references/nitpicks.md">nitpick vault</a></i></td><td colspan="2"></td></tr><tr><th colspan="4">Influences</th></tr><tr><td colspan="4"><a href="https://github.com/matheusml">Matheus Lima</a> on documenting the complexity you avoided</td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●○○</td><td>cost ●○○</td><td>quality it buys ●●○</td></tr></table>

</details>

<details><summary><h3 id="a5">A5 · Hardening</h3></summary>

<a id="a5a"></a>

#### A5.a · Full scores and the held lists

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a5a-dark.svg"><img alt="A5.a · Full scores and the held lists" src="docs/build-loop/a5a-light.svg"></picture>

<p><b>Full bars.</b> Before a PR or a release, hardening opens a new review phase with every score at its full bar. The orchestrator gathers everything held back so far: findings held for later and the audit list.</p><p><b>Hardening slices.</b> It plans those items as slices. Red writes thorough tests for every item, including edge cases, green fixes what fails, and the full test suite runs on a sandbox. <b>Review rounds</b> follow the ladder (A4) at full scores.</p>

<ul><li>🛡 <b>Quality.</b> Everything held back is gathered, so nothing is lost before release.</li><li>⏱ <b>Time.</b> Full runs go to a sandbox, so this machine stays free.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/phases.md">phases.md</a></i>)</td><td><b><a href="skills/adaptive-hardening/SKILL.md">adaptive-hardening</a></b></td><td><b><a href="skills/test-quality/SKILL.md">test-quality</a></b></td><td colspan="1"></td></tr><tr><th colspan="4">Tools</th></tr><tr><td><i><a href="docs/tools/review-ledger.md">review-ledger</a></i> <span title="grey area: a program plus judgement">◐</span></td><td><i><a href="skills/boat/SKILL.md">sandbox</a></i></td><td colspan="2"></td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●●○</td><td>cost ●●●</td><td>quality it buys ●●●</td></tr></table>

<a id="a5b"></a>

#### A5.b · Review bots and the merge

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a5b-dark.svg"><img alt="A5.b · Review bots and the merge" src="docs/build-loop/a5b-light.svg"></picture>

<p><b>Weighing bot findings.</b> Review bots read each push. The orchestrator weighs each finding by how much it really matters. A real bug gets fixed in every case, with a failing test first. A rare or pre-existing issue gets a one-line reply and goes on the follow-up list. A matter of taste, or a wrong finding, gets a one-line reply with proof.</p><p><b>Pushes.</b> Fixes go out as one push per pass, and after three passes only real bugs are fixed. When every finding has an answer, I merge or release.</p>

<ul><li>💰 <b>Tokens.</b> One push per pass keeps the bots from re-reviewing half-done fixes.</li><li>⏱ <b>Time.</b> Rare or old issues get a one-line reply and a follow-up, not a fix now.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/bots.md">bots.md</a></i>)</td><td><b><a href="skills/pr-stacks/SKILL.md">pr-stacks</a></b></td><td><b><a href="skills/publishing-scrub/SKILL.md">publishing-scrub</a></b></td><td colspan="1"></td></tr><tr><th colspan="4">Tools</th></tr><tr><td><i><a href="skills/build-loop/references/bots.md">review bots</a></i></td><td colspan="3"></td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●●○</td><td>agent time ●●○</td><td>cost ●●○</td><td>quality it buys ●●○</td></tr></table>

</details>

<details><summary><h3 id="a8">A8 · Choosing a model</h3></summary>

<a id="a8a"></a>

#### A8.a · Who builds

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a8a-dark.svg"><img alt="A8.a · Who builds" src="docs/build-loop/a8a-light.svg"></picture>

<p><b>Reuse first.</b> A builder or fixer whose last thread still has room and a warm cache is reused, since starting fresh costs time and tokens. Otherwise the Claude budget decides: Sonnet or Opus when it's healthy, Sol when it's low.</p><p><b>Plan sizes.</b> My plans set the budgets: $100 a month for Claude (Opus and Fable), $100 for ChatGPT (Codex, which runs Sol) and $20 for Google's Pro plan (Antigravity, which runs Neon and a separate Sonnet pool). The two $100 plans carry the building and reviewing; the $20 plan is why Neon reads only for legibility.</p>

<ul><li>💰 <b>Tokens.</b> A thread with room and a warm cache is cheaper than a new session.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/roles.md">roles.md</a></i>, <i><a href="skills/build-loop/references/slots.md">slots.md</a></i>, <i><a href="skills/build-loop/references/budget.md">budget.md</a></i>)</td><td colspan="3"></td></tr><tr><th colspan="4">Tools</th></tr><tr><td><i><a href="docs/tools/vigil.md">vigil</a></i> <span title="legible core">◎</span></td><td colspan="3"></td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●○○</td><td>cost ●○○</td><td>quality it buys ●●○</td></tr></table>

<a id="a8b"></a>

#### A8.b · Who reviews, and why they alternate

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/build-loop/a8b-dark.svg"><img alt="A8.b · Who reviews, and why they alternate" src="docs/build-loop/a8b-light.svg"></picture>

<p><b>Never the author.</b> Each review type has its own rule. The common thread is that a reviewer never shares a bundle with the author, because a model tends to approve the mistakes it would make itself. Alternating models across rounds means each one's blind spots get a second, different reader.</p><p><b>The rules per review.</b> A <b>second opinion</b> is a fresh session, and the last one in <b>hardening</b> is always Opus. In rounds 1–2 and 4–5 the reviewer comes from a different bundle than the author; the same model is fine when it is cheaper and did not write the code. The <b>spec gate</b> is never the model that wrote the tests.</p>

<ul><li>🛡 <b>Quality.</b> A reviewer never shares a model bundle with the author.</li><li>💰 <b>Tokens.</b> Neon reads for legibility only, to spend its budget where it is strongest.</li></ul>

<table><tr><th colspan="4">Skills</th></tr><tr><td><b><a href="skills/build-loop/SKILL.md">build-loop</a></b> (<i><a href="skills/build-loop/references/roles.md">roles.md</a></i>, <i><a href="skills/build-loop/references/reviewers.md">reviewers.md</a></i>, <i><a href="skills/build-loop/references/providers.md">providers.md</a></i>)</td><td colspan="3"></td></tr><tr><th colspan="4">Tools</th></tr><tr><td><i><a href="docs/tools/review-ledger.md">review-ledger</a></i> <span title="grey area: a program plus judgement">◐</span></td><td colspan="3"></td></tr><tr><th colspan="4">Influences</th></tr><tr><td colspan="4"><a href="https://alignment.anthropic.com/2025/bumpers/">Anthropic</a>'s "many independent catches" (defense in depth)</td></tr><tr><th colspan="4">Value <span>(a rough feel, not measured)</span></th></tr><tr><td>my time ●○○</td><td>agent time ●○○</td><td>cost ●○○</td><td>quality it buys ●●●</td></tr></table>

</details>

</details>

### Model quirks

*[Model quirks](docs/model-quirks.md)* lists each model's habits that cost time or quality, what we do about each, and the evidence.

### What I measure, and what I watch others notice

Two budgets bound this work, and one measure says whether it was worth it. Money is tokens, counted against each provider's usage windows by [usagewindow](https://github.com/mikenrafter/usagewindow), plus cloud sandbox hours. Attention is the turns and minutes a feature takes from me. Quality is what the scored review rounds in review-ledger report. [agentpace](https://github.com/mikenrafter/agentpace) times every agent run, which is where the agent-time dots in the build loop come from, and each slice records its size and review rounds so its size limits can be tuned from evidence. Two regular runs turn all of this into something I can read.

A **[retro](skills/retro/SKILL.md)** reads my recent agent sessions and review ledgers, and estimates what each decision cost. The first one covered ten days and about a dozen projects, and its costliest finding was my own habit: adding acceptance criteria after a build had started. Why I put myself through it is in [A0.5](#a0). Each retro also checks every diagram and explainer here against what really happens, and rebuilds the agent times. The **[practice watch](skills/practice-watch/SKILL.md)** runs every Friday. It collects what the engineers I learn from have published, compares it with these skills, and says what, if anything, I should change.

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
