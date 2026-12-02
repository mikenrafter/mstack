---
name: workset-walkthrough
description: >-
  Use when the owner asks for four or more things at once (ideas, features,
  changes, research threads), or hands over a large draft, design or research
  set to clarify, harden and approve. Also use when an answer from the owner
  reframes several earlier decisions at once.
---

# Workset walkthrough (owner, 2026-12-01)

A large request hides differences in how the owner and the agent picture the
work. Ask about it as one block and you get one vague approval. Walking it
item by item, each question showing what the agent currently thinks, surfaces
those differences early. The owner sees the agent's picture and can say "not
that". First run: the unified-fields walkthrough, 17 questions
(`mstack.research/unified-fields/walkthrough.md`).

## 1. Capture before you shape

- Save the owner's words verbatim to `<project>.research/<topic>/owner-notes-<date>.md` before
  any work. Mark pasted text from elsewhere if the owner says so.
- Search for earlier work on each item before asking about it. Ask where it lives only when the
  search comes up empty, and give the owner your best guesses.

## 2. Draft first, then walk it

Walk a concrete draft, not an empty page. If there is none, write a first draft or delegate one,
then walk that draft. A question must point at something specific the owner can accept or correct.

## 3. Order the questions by dependency

- Foundations first: definitions, units and scales.
- Then the rules built on them: thresholds, orders and responses.
- Then applications: experiments, formats and what to learn or adopt.
- Last, anything outward-facing: installing, publishing, telling others.

Give each question a running ID with a short prefix (`UF 1`, `UF 2`, …). A follow-up opens with
"Following on from <ID>:".

## 4. Each question

Use the inbox tool (`ask_async`) when it exists. Without it, use the owner's question-block format
from the global instructions. Each question:

- **Stands alone.** It names the item and what the draft says now. The owner may see only the card.
- **Shows the current picture** in the option preview: the table, the levels, the rule or the
  order, as concrete as a reader needs to disagree with it.
- **Has 2–4 options.** The recommended one comes first and is marked, with a short "Change it"
  or custom-answer option. Use multi-select when the choices are not exclusive, such as
  "which of these frustrate you".
- **Carries a default.** Work that does not depend on the answer keeps going (global instructions).
- **Is one decision.** If a question needs two answers, split it.

## 5. Pace and adapt

- Send two or three independent questions at a time. Send the next batch as answers arrive, and
  shape it from them.
- **When an answer goes past the options**, as with "yes, and …", "very close, but …" or a
  reframing, write the follow-up from the owner's words. If the reframing changes earlier
  questions, send one question that supersedes them and mark them superseded. Do not re-ask
  settled items.
- **When answers interact, check that they still square.** Say plainly if they do, and name any
  real tension and how the draft will handle it. If the owner asks "do these contradict?", answer
  with the structure: which answer is content and which is framing.
- **When an answer says the work should build on something existing**, re-check what exists and
  fold the new item into it, not beside it.

## 6. Log every answer as it lands

Keep `walkthrough.md` next to the drafts: one row per question with ID, topic, the answer, and
the change to the drafts. A superseded row stays, marked superseded. This is the record the fold-in
works from, and it is what lets the owner review the decisions later at a glance.

## 7. Close in one pass

- When the last answer lands, write "walkthrough closed" in the log.
- Fold every row into the drafts in one pass. Delegate it if the drafts are long, with the log as
  the binding contract and a request to flag any place where the decisions do not square.
- Ask one final question for anything outward: install, publish, push. List exactly what it
  covers.

## What it is not

- Not a requirements interview from scratch. There is always a draft to react to.
- Not a way to stall work. Other work continues while questions are open, and defaults apply.
- Not for one or two items. Ask those directly.
