# build-loop reference: which provider runs a Claude role

## Sonnet through Antigravity first (owner, 2026-12-03)

T3's `antigravity` provider serves Claude Opus 5.5 and Sonnet 5.5
(`providerInstanceId: antigravity`, model `claude-opus-5-5` or `claude-sonnet-5-5`, option
`thought_level`). Those runs draw Google's Antigravity plan, not the Anthropic 5-hour and weekly
windows. Anthropic counts claude.ai and Claude Code against one shared pool
([Max plan usage](https://support.claude.com/en/articles/11014257-about-claude-s-max-plan-usage));
Google keeps non-Gemini models on a separate fixed rate limit and publishes no sizes
([Antigravity plans](https://antigravity.google/docs/plans)). Codex draws its own ChatGPT plan
([Codex limits](https://help.openai.com/en/articles/20001625-understanding-chatgpt-and-codex-usage-limits)).

**Rule.** Dispatch every delegated Sonnet role to `antigravity` first (model `claude-sonnet-5-5`).
Opus and Fable stay on `claudeAgent`: the owner's plan is small, and its Claude/GPT pool ran out
before the first Opus run did any work (2026-12-03, "Third-party quota reached", reset in ~5 h).
On `claudeAgent` a Sonnet implementer role runs as **the Opus implementer (model id in SKILL.md's role table) at
medium effort** instead (owner, 2026-12-17, after Slopalytics' cost-per-task figures: "Opus medium is the blend I want in
most cases"). Only the implementer role is held to Antigravity (owner, 2026-12-22); Sonnet research or review rounds may
run on `claudeAgent`. Complex, loosely specified or tricky work takes the Opus implementer at high effort even when
Antigravity serves Sonnet; Sonnet implements only well-specified work, never at high or xhigh effort, and may run research
rounds (owner, 2026-12-22: Sonnet "produces more tokens per solution"; "It's basically paying for a little
more quality upfront rather than doing it iteratively through multiple rounds"). Opus-written code is reviewed by Sol or Fable, never Opus (R2). Move a Sonnet
implementer role to `claudeAgent`, as the Opus implementer at medium effort, when:

- Antigravity's Claude quota is low, exhausted or unknown (authentication errors are excluded; run the sign-in probe below first) (`antigravity-budget-*` advisories, or a
  rate-limit error on the run; record the reset and fall back, do not wait);
- the run needs over 64k output tokens in one reply (reported Antigravity cap), or Claude Code
  hooks and plugins.

The orchestrator stays on its own provider. Brief an Antigravity Claude run as a Neon run: no hooks,
so it calls the vigil `notices` tool once, and the quirk lines in `quirks-neon.md` that concern the
harness (ending a turn with background work running, the ~4–5 minute cache, a fresh agent past
~100k context) apply until a Claude-on-Antigravity trial shows otherwise.

**Measure first:** the Claude window's size and refresh (users report multi-day refreshes for
Claude while Gemini refreshes in 5 hours), whether its cache behaves like Neon's, and whether
Claude runs draw down the Gemini pool. Record each in `slots.md` evidence.

Test: with Antigravity's Claude quota available, the next delegated Sonnet run has
`providerInstanceId: antigravity`; when that quota is out, it goes to `claudeAgent` as
the Opus implementer at medium effort with a one-line reason, and its review-ledger round names a
non-Opus reviewer; no Sonnet implementer run goes to `claudeAgent`; no Opus or Fable run goes to Antigravity.

## Antigravity sign-in: probe before asking (owner, 2026-12-16)

A "sign-in required" from vigil usage, or `agy` saying T3 authentication is unavailable or
expired, often means only that the stored token lapsed. T3 refreshes it on the next real run.
Before asking the owner to sign in, run a probe: `delegate_task` with `providerInstanceId:
antigravity`, model `gemini-4-neon`, `thought_level: low`, task "Reply with exactly: OK",
`mode: wait`. Then run `agy --print /usage` and expect exit 0 with tab-separated pool rows.
Ask the owner to sign in (T3 Settings → Providers → Antigravity) only when the probe itself
fails, and quote its error. A sign-in or expired-token advisory is not unknown quota. Only a failed probe permits falling back for authentication to `claudeAgent`, as the Opus implementer at medium effort. Test: after a "sign-in required" advisory, the next action is the
probe; a successful probe does not trigger an authentication fallback, and a failed probe permits the Opus implementer at medium effort on `claudeAgent`.

## Neon: at most two at once (owner, 2026-12-16)

Run at most two Neon (Gemini) agents at the same time; a third waits for one to finish. The owner:
"You should not be running three neon agents in parallel ... we will run out of budget if you do
that very often." Check the hold before each Neon dispatch: no more than two Neon items active.
