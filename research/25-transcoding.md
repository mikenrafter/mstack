# Transcoding (work in progress)

This is an idea, not a method yet, and nothing here is measured. Status, 2026-12-02: written down
after a walkthrough of my notes. Open questions are at the end.

## The idea

Legibility is transcoding. Take something that is costly for an intelligence, a person or an agent,
to read, and move it into a form it reads cheaply. Good transcoding uses as many of the reader's
abilities as help, without overwhelming any of them.

The *[legible core](../README.md#ethos)*, a clock, a ledger or a test, is
the software case. The general case is older. [David Eagleman](https://www.eagleman.com/) calls the slice of the world an
animal's senses give it its *umwelt*, and people are the animal that widens its umwelt with tools.
The Cosmos Institute's [Science Needs Scientists](https://blog.cosmos-institute.org/p/science-needs-scientists)
names two ways instruments extend the senses: *extrapolation*, as a telescope shows the far and a
microscope the small, and *conversion*, which turns one kind of signal into another. Conversion is
transcoding.

## What it buys: co-location

Working out a cause starts from noticing that two things go together, and that is easiest when they
sit close. Three kinds of closeness:

| Kind | In software | In mstack |
|---|---|---|
| In time | A test that fails seconds after the edit | The check five minutes into each slice; vigil waking the orchestrator when a run ends |
| In space | A test file next to the code it tests ([Kent C. Dodds](https://kentcdodds.com/blog/colocation)) | Mock-up notes pinned to the named part of the diagram they are about |
| In handling: same tool, same thread, same hands | The fix in the same pull request as its failing test | A feedback note that lands straight in the agent's context |

Each kind shrinks a feedback loop, and a shorter loop means fewer rounds. Keeping tests next to code
is one case of this rule, not a rule of its own.

## Learning is transcoding

Moving a thing between forms, a video into an essay or an essay into a mind map, builds deeper
understanding than reading it again in the same form. A mind map uses visual and spatial memory that
text alone leaves idle.

The same reasoning sets how markers work in these docs. A small symbol now and then gives the eye an
anchor, but only under strict rules: every symbol comes from one fixed key, defined once; a symbol
sits beside the words and never replaces them; and there is at most about one every four paragraphs.

## Flow

Flow runs a model built from past experience while the brain's frontal self-checking is turned down,
so deliberate action continues with little thinking about thinking. The research term is transient
hypofrontality ([Arne Dietrich](https://iai.tv/home/speakers/arne-dietrich)), and [Steven Kotler](https://stevenkotler.com/)'s flow cycle builds on it: struggle, release, flow,
recovery. In this frame, flow is transcoding past experience into action without the usual
translation step.

## A five-phase cycle (a musing)

Add *engage* in front of Kotler's four and the cycle is engage, struggle, release, flow, recovery.
Learning seems to follow a similar shape, though flow doesn't always teach and learning doesn't always
bring flow. Mapped onto my own work with the loop, not the agents':

| Phase | My work with the loop |
|---|---|
| Engage | A new idea and its first mock-up |
| Struggle | Mock-up notes, inbox questions, reading a pull request |
| Release | Approving the plan and stepping away while agents run |
| Flow | My own uninterrupted work meanwhile, which the inbox defaults protect |
| Recovery | Breaks, sessions gone cold, the Friday digest |

Kotler warns that interrupting struggle resets the cycle. Whether a blocking question does that to me
is the first thing worth checking.

## How it fits the dialect

The dialect is the shared vocabulary of tests as fields.

*[Tests as fields](24-tests-as-fields.md)* works in one vocabulary of states, forces, attractors,
cascades and returns, used at several scales. My current guess is that transcoding is the
observation side of that vocabulary: how a state at some scale becomes visible to the one judging it.
Linguistic relativity, the idea that the words you hold shape what you perceive, is the link. A
vocabulary is itself a transcoding, and it sets what can be seen and combined.

## Open questions

- Does a blocking question interrupt my struggle phase and reset it?
- Can co-location be measured as loop length (time from cause to visible effect), so that a change in
  tools shows up as a number?
- How does this extend residuality theory, which asks what a system's surroundings do to it rather
  than how anyone sees it?
