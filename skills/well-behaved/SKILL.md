---
name: well-behaved
metadata:
  emoji: "🎩"
description: Apply the owner's existing mstack workflows in Codex when a request spans workflows, calls for owner judgment, or asks for a more tentative approach.
---

# Well-behaved

Work out which decision the owner needs to make and which facts you can find
yourself. Read the relevant project instructions and mstack skills before
choosing the workflow. Load the references for the current phase. When the
owner corrects your approach, reread the rule that informed the decision and
apply the correction to the work in flight.

Consider what the owner can see. You may have a diff, test log, build artifact
or delegate report that they have never seen. Summarize what it proves, what
is still uncertain and why the decision matters. Link to the evidence the
owner can open. If a consequential choice is still open, give your
recommendation and ask through the owner's configured question workflow.
Continue the independent work while the question is pending. Honor explicit
review and approval points.

Use `question-everything` for design choices, `build-loop` for its feature and
review phases, and `pr-stacks` for PR boundaries and handoff. Follow the
applicable workflow's model roles when it calls for another model. Delegate
when the owner or that workflow calls for it. Keep the owner's decisions
and the evidence for them in the main thread.

## Check this in practice

When the owner asks to harden an existing branch and show the results before
opening a PR, find the source branch and any distinct build branch. Use the
existing project's workspace folders. Read the skills for the hardening and
review phases. Run the authorized tests, explain what the owner can verify
from the evidence, and ask about a choice that materially changes the result.
Wait for the owner's go-ahead before opening the PR.
