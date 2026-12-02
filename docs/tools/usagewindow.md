# usagewindow

usagewindow tracks how much of a coding agent's usage window is used, schedules a session to resume after a limit resets, and helps an agent compact its own context. It runs as a local daemon with a command-line client, a web UI and an MCP server.

## What it replaces

Coding-agent plans meter usage in windows: a 5-hour and a weekly window on my Claude plan, a weekly window on my Codex plan. Whether the budget is low, and when a window resets, used to be a guess. usagewindow tracks each window so the build loop can read it, and it can continue a session after a reset.

## How the build loop uses it

1. The loop reads the remaining budget per window. It never infers weekly headroom from a combined percentage.
2. For Claude and Codex, at 15% left, the loop changes roles (Neon switches at 20%). A low 5-hour Claude window means waiting for the reset or moving work to another provider for now. A low weekly window means switching that provider's roles until its weekly reset.
3. If a window or an adapter reports nothing, the loop treats the budget as unknown and keeps its current roles.
4. When a window recovers, roles return to the defaults at the next phase boundary, and the next phase says so.
5. When context gets large or a limit is near, the agent compacts itself at a phase it chooses and can schedule its own resume through usagewindow. The session continues in the same state.

vigil reads usagewindow too. On the main session's waits it notices changes in Claude usage-credit state and ends the current wait with an event. Without usagewindow, vigil falls back to reading recent Claude Code session transcripts.

## Limits and status

The README says it plainly: this is work in progress, and you may hit bugs, security or performance issues, or awkward UX. The daemon, CLI, adapters, MCP server and Nix package build as one workspace. It has adapters for Claude Code, Codex and a generic fallback, and hook support for Cursor.

Automatic resume after compaction (reseed) is off by default. It turns on only when you set a summarizer, the models, and an estimated cost for reseeding and for waiting out the reset. The tool does not invent prices.

The MCP endpoint binds to loopback by default. Put authentication and TLS in front of it before exposing it.

## Repository

[github.com/mikenrafter/usagewindow](https://github.com/mikenrafter/usagewindow)
