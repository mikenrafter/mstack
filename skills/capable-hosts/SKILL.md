---
name: capable-hosts
description: >-
  Use when deciding whether a build, compile check, test suite or emulator may
  run on the current host instead of Boat, or before a remote screenshot or
  fidelity capture that needs the changed code to compile first.
---

# Which hosts can build

Check `hostname` first. Only a capable host runs heavy work locally.

| Host | Capable | Notes |
|---|---|---|
| void | yes | 64 GB RAM, 12 Intel vCPUs. The owner's workstation; the owner reserves capacity for their own use with `qex-reserve` presets, so submit heavy work through qex |
| nixed | no | About 8 GB, shared; follow [low-ram-hosts](../low-ram-hosts/SKILL.md) and use Boat |
| sonic | no | About 8 GB; same as nixed |
| dallas-out | never | Tailscale exit node, 2 vCPUs, little RAM. Run nothing there |

Hosts not listed are not capable until the owner says otherwise (owner, 2026-11-28).

## Compile before a remote capture

A remote screenshot or fidelity capture costs a Boat cycle, so the changed code must compile
first. On a capable host, run the project's analyzer or compile on the changed files locally
(for example `flutter analyze <files>` or `./gradlew compileDebugKotlin`). Elsewhere, run the same
check in the Boat sandbox that will take the capture, before starting the emulator. Capture only
after it passes (retro 2026-11-28: two noncompiling commits each cost a Boat cycle on edge).
