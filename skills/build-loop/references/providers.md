# build-loop reference: which provider runs a Claude role

## Claude through Antigravity first (owner, 2026-12-03)

T3's `antigravity` provider serves Claude Opus 5.5 and Sonnet 5.5
(`providerInstanceId: antigravity`, model `claude-opus-5-5` or `claude-sonnet-5-5`, option
`thought_level`). Those runs draw Google's Antigravity plan, not the Anthropic 5-hour and weekly
windows. Anthropic counts claude.ai and Claude Code against one shared pool
([Max plan usage](https://support.claude.com/en/articles/11014257-about-claude-s-max-plan-usage));
Google keeps non-Gemini models on a separate fixed rate limit and publishes no sizes
([Antigravity plans](https://antigravity.google/docs/plans)). Codex draws its own ChatGPT plan
([Codex limits](https://help.openai.com/en/articles/20001625-understanding-chatgpt-and-codex-usage-limits)).

**Rule.** Dispatch every delegated Opus or Sonnet role (green, fixes, tier-1 review, argue, research)
to `antigravity` first. Use `claudeAgent` instead when:

- Antigravity's Claude quota is low, exhausted or unknown (`antigravity-budget-*` advisories, or a
  rate-limit error on the run; record the reset and fall back, do not wait);
- the model is Fable, which Antigravity does not offer;
- the run needs over 64k output tokens in one reply (reported Antigravity cap), or Claude Code
  hooks and plugins.

The orchestrator stays on its own provider. Brief an Antigravity Claude run as a Neon run: no hooks,
so it calls the vigil `notices` tool once, and the quirk lines in `quirks-neon.md` that concern the
harness (ending a turn with background work running, the ~4–5 minute cache, a fresh agent past
~100k context) apply until a Claude-on-Antigravity trial shows otherwise.

**Measure first:** the Claude window's size and refresh (users report multi-day refreshes for
Claude while Gemini refreshes in 5 hours), whether its cache behaves like Neon's, and whether
Claude runs draw down the Gemini pool. Record each in `slots.md` evidence.

Test: with Antigravity's Claude quota available, the next delegated Opus green or review run has
`providerInstanceId: antigravity`; when that quota is out, the dispatch goes to `claudeAgent` with a
one-line reason, and no Fable run ever goes to Antigravity.
