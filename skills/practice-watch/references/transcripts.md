# Transcripts

Read this when cleaning a video or audio transcript.

## Context edit

Captions after rolling-duplicate removal are still speech, not prose. Edit
them into a reading copy in the speaker's first-person voice. Read in source
order. Start a paragraph when the topic, example or step in the argument
changes. Join sentences cut by the source's minute markers. Remove hesitation
sounds, stutters, false starts and redundant restatements. Keep the claims,
caveats, attributions, examples, jokes and meaningful repetition. Preserve the
speaker's order and approximate wording. Use the references ledger to repair
names when the context identifies the reference. Do not add facts from the
ledger that the speaker did not say. Flag unclear phrasing when the meaning
cannot be recovered. Keep meaningful audience cues. Mark the result as a
reading copy: verify quotations against the recording.

Place `[00:00]`, `[05:00]` … on their own lines at the nearest practical
sentence boundary, using the local caption cues. Remove all other timestamp
markers.

## Speakers

Keep real speaker changes if the source identifies them. Label a change with
the speaker's name when the source gives it; otherwise use `Speaker 1`,
`Speaker 2`. Never infer an identity from wording alone. For a single voice,
add no labels.

## Inline links

At a source's first mention, link the work or thinker to a lawful publisher,
DOI, encyclopedia or reference page. Never link a pirated copy. The separate
references ledger keeps the full list, exact timestamps and the same links.

## What the 2026-12-06 comparison found

Three approaches were tried on an eight-minute excerpt of a 38-minute talk:
a context edit, a Python reflow and a Python regex. The context edit won on
paragraph structure and phrasing; the reflow sometimes split an idea, and the
regex left phrase-level repeats and damaged a meaningful "uh-oh". All three
used the supplied captions, so audio accuracy and multiple-speaker handling
remain untested. The full comparison is
`mstack.research/practice-watch/2026-12-06/tool-tests/comparison.md`.
