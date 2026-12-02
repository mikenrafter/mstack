# Boat sandboxes

[Boat](https://boat.dev) rents full Linux virtual machines, which it calls sandboxes: x86_64 Ubuntu with passwordless `sudo`, Docker and common toolchains, billed per second while running. The build loop sends builds, test suites, APKs and emulator runs to them. Agents drive a sandbox through the `boat` command line.

## What it replaces

My two small machines have about 8 GB of RAM each, and one of them is aarch64. The agent sessions share that memory with every test or build they start. A single runaway test used about 6 GB. When memory runs out, the kernel kills the biggest process, which is usually the test. Before I changed a service setting, systemd also stopped the whole unit, and every agent session in it died. Queuing heavy runs locally was no better: it cost 20 to 120 minutes of waiting on 2026-11-11.

A sandbox has its own memory. The default size is about 8 GB, so I run one Gradle or emulator job at a time. My workstation, with 64 GB, can run heavy work too, through a job queue. A machine I have not checked counts as not capable.

## How the build loop uses it

1. Briefs for implementers and reviewers name a project wrapper script, not a local runner. The wrapper syncs the worktree, fixes the Nix socket, runs the command detached in a sandbox, and returns the exit code and log.
2. Every brief that runs Boat names the sandbox id. Wrappers refuse another project's sandbox and start a stopped one only when told to.
3. Source goes in as a git bundle, so no Git credentials enter the sandbox. Keys, tokens and signing keystores stay out of it.
4. A long job runs detached. The agent waits on it with a background `boat exec --attach`, and vigil holds the session meanwhile.
5. Local runs are for one or two quick checks, or for when a vigil advisory says Boat hours are at or below 10%.
6. Changed code must compile before a remote screenshot capture, since a capture costs a Boat cycle.

## Limits and status

Boat costs plan hours and a limited number of starts per day. A `large` sandbox bills at twice the rate. A stop and resume costs a start. By default I stop a sandbox after a batch and never leave one up overnight, and under a deadline I keep it up for the window.

Nothing survives a stop except the disk, and the IP changes on each resume. Past 40 GB of used disk, I start a fresh sandbox from a small snapshot. A 49 GB snapshot stopped hydrating, while a 3 GB one was ready in about 10 seconds. A sandbox is reachable only through the CLI. I do not quote prices from memory: `boat limits` gives the current numbers.

## Where it lives

The **[boat skill](../../skills/boat/SKILL.md)** has the commands and rules. **[capable-hosts](../../skills/capable-hosts/SKILL.md)** and **[low-ram-hosts](../../skills/low-ram-hosts/SKILL.md)** say which machine runs what.
