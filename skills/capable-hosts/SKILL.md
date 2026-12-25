---
name: capable-hosts
metadata:
  emoji: "🖥️"
description: >-
  Use when deciding whether a build, compile check, test suite or emulator may
  run on the current host instead of Boat, or placing heavy work across local qex and Boat, or before a remote screenshot or
  fidelity capture that needs the changed code to compile first.
---

# Which hosts can build

Run `env-lines --check` before dispatch and copy its complete output into every child
brief. The checked host policy and measured tool paths live in `bin/env-lines`;
children use the supplied block instead of probing for tools or guessing limits.
A missing required tool blocks dispatch until the inherited PATH is repaired.
Only a capable host runs heavy work locally. Unknown hosts require owner approval.
The block's local limits do not grant an exception: local activation on a host
that disallows heavy work still needs explicit authorization.

## Place heavy work before dispatch

The orchestrator decides placement for every heavy job it dispatches or asks for in a brief, before dispatch, and records a placement line in that brief and the run's agentpace plan or receipt ledger.

Heavy includes a full test suite, release build, emulator or capture run, a test run beyond
one or two files (the existing low-ram-hosts boundary), or any job expected to take ten minutes
or more. Shorter local jobs still follow qex's minutes-or-more queue rule. Host eligibility
above applies first; an idle queue never makes an incapable host capable.

Read `qex info` for load and budget, and `qex list --json` for job records. The latter is a JSON
array with `state`, `id`, `name`, `command`, `cpu`, `mem` and `tags`; `cpu` is cores and `mem`
is bytes. Count `state: "running"` and `state: "queued"`, excluding terminal records.
Existing jobs have no reliable heavy label, so count all active jobs conservatively.
For example, `qex info` reports `jobs running: 1`, `jobs queued: 0`, `cores: 9 of 9 in use`;
the matching JSON record has `state: "running"`, `cpu: 9`, `mem: 17179869184`, `tags: []`.

Check Boat capacity under the [Boat skill](../boat/SKILL.md), which covers sandbox ownership,
resources, starts and credit; read it in full when using Boat. Use `boat list`, `boat info ID`,
`boat billing status` and the sandbox's saved run/process state. Capacity means a sandbox
can take this job now, including an allowed start; a running sandbox alone proves nothing.
If any job is running or queued locally (count every active job, since qex has no heavy
label) and Boat has capacity, send the new heavy job to Boat. When no job is running or queued
locally, run it locally through qex. Do not stack local heavy jobs while usable Boat capacity sits idle.
Serialize your placement decisions and submissions, and rerun the helper immediately before
each submission; record the line from that run. Independent orchestrators can still race: this check reserves no capacity.

Run `scripts/placement --boat bx_ID` after verifying that sandbox's capacity, or
`--boat-unavailable "reason with measured limit"`. It reads live qex JSON, checks the host,
and prints one line. It neither starts jobs nor checks Boat; unknown queue data is an error.
Copy the line into the brief and plan/ledger, alongside the job ID:

```text
placement: boat bx_ID (local qex: 1 running, 2 queued; all active jobs counted)
placement: local (local qex: 0 running, 0 queued; all active jobs counted)
placement: local (local qex: 0 running, 1 queued; all active jobs counted; Boat unavailable: credit 0, no sandbox can start)
placement: local (local qex: 1 running, 0 queued; all active jobs counted; orchestrator exception: DB copy 12m > remaining local wait 3m)
```

If Boat is unavailable, record why and use local qex only on an eligible host, retaining
its memory/disk limits and at least 1 GB free on `/`. Never skip qex because it waits.
If Boat placement needs a local-only resource (device or local DB), the implementer reports
that dependency and records a proposed exception; the orchestrator decides before the run.
Staying local is also allowed when measured state-transfer/setup time exceeds the remaining
local wait. Record both estimates and the reason, for example
`--local-exception "DB copy 12m > remaining local wait 3m"`; this option requires the
orchestrator's decision and cannot waive a host ban. A device exception needs no time
estimates: name the device, for example `--local-exception "needs the USB phone on this host"`.
The helper recognizes only the capable hosts listed above; on any other host it refuses local placement. A standalone agent owns both roles.

## Compile before a remote capture

A remote screenshot or fidelity capture costs a Boat cycle, so the changed code must compile
first. On a capable host, run the project's analyzer or compile on the changed files locally
(for example `flutter analyze <files>` or `./gradlew compileDebugKotlin`). Elsewhere, run the same
check in the Boat sandbox that will take the capture, before starting the emulator. Capture only
after it passes (retro 2026-11-28: two noncompiling commits each cost a Boat cycle on edge).
