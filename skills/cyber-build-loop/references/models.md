# Model denials and assignments

Apply this denial list across the workflow:

- Anthropic Claude Opus versions below 4.6 and versions 5 or higher.
- All Anthropic Claude Sonnet and Haiku models.
- OpenAI GPT models below 6.1, and GPT-6.2 Sol at every effort and in every bundle.
- All Terra and Luna models.

Choose from the remaining models available in the assigned environment. Lane
eligibility follows the inputs and workspace isolation described in `lanes.md`.
Read that reference in full for its firewall, admission and retrieval gates.

## MAVERICK vendor pairs

Use DeepSeek and OpenAI GPT-6.1 Sol in parallel. Assign Ghidra to one and
Binary Ninja to the other. Give each its own workspace and the same pinned
vendor inputs, functional question and evidence criteria.

Keep the first 30 minutes independent. At the cutoff, freeze the available
notes with hashes. Exchange concise vendor-only findings, conflicting claims
and the next concrete checks. Preserve each worker's assigned technique and
isolation. If tooling is unavailable, record the blocker and continue the
other track. Exclude clean implementers and clean workspaces from the exchange.

## Provenance

Record provider, exact model version and reasoning effort from the execution
record. Mark effort unknown when the provider does not expose it. Record the
input hashes, lane, tools and scope next to the result.
