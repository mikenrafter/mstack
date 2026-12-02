# vigil

vigil keeps a coding agent's turn open while it waits for a build, a log line, a process, a port or a URL, and tells the agent what changed when it wakes. It is an MCP server and a command-line tool.

## What it replaces

Agents wait on builds, CI, other agents and usage limits. The usual workaround is a background `sleep 270 && echo keepalive` that wakes the agent every few minutes to keep the session alive and the prompt cache warm. Each wake is a full model turn that learns nothing, and when one link in the chain breaks, the cache expires. In my usage data, turns started by those ticks carried about a quarter of my estimated Claude spend.

vigil replaces the sleep with one call, `keepalive`. The agent says what to watch. The call blocks until something on the list happens or the time window ends, then returns what changed, how long it has been and what to do next. A small judge model can decide what a fixed rule cannot, such as whether a log shows a failed build.

## How the build loop uses it

1. The main session starts one hold, a watch on the work itself, and keeps it for the whole run.
2. Each delegated run goes into the hold as an item, with agentpace's P80 as its expected time. A run that goes past it raises an overdue note.
3. The main session runs `vigil keepalive` in the background and acts when it returns, so my messages still get through.
4. A process or queued build ends its own item. A delegated run with nothing to sense is closed with `vigil hold done`.
5. The window length follows the prompt cache. On a one-hour cache the main session blocks up to 50 minutes per call, about 11 times fewer model calls than 270-second ticks. On a five-minute or unknown cache it stays at 270 seconds. Codex is always 270 seconds.

Finished items go to a local ledger with their estimate and actual time, which agentpace reads.

## Limits and status

This is an early release, 0.1.0. I use it daily with Claude Code and Codex on Linux. It has not been tried on macOS, and only those two agents are tested.

Nothing watches between calls. If the agent stops calling `keepalive`, nothing wakes it, and vigil cannot start or resume a session. Each return is still a model turn, and I have not measured vigil against the sleep loop. What changes is that a turn arrives early when something happens, with the evidence attached.

The judge is a small model and makes mistakes, so I use a fixed rule when one is enough.

## Repository

[github.com/mikenrafter/vigil](https://github.com/mikenrafter/vigil). My agent instructions are in **[the vigil skill](../../skills/vigil/SKILL.md)**.
