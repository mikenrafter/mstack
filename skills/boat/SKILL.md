---
name: boat
metadata:
  emoji: "⛵"
description: >-
  Use when a task mentions Boat, a sandbox id (`bx_...`), "Box"/ascii, a
  remote x86_64 build or test host, or when local RAM, CPU or architecture
  (aarch64) is not enough.
---

# Boat

Boat (boat.dev) rents full Linux VMs ("sandboxes"): x86_64 Ubuntu, user
`user`, home `/home/user`, passwordless `sudo`, Docker and common toolchains,
billed per second while running. Older docs and third-party skills call it
**Box** (`box` CLI, `box.ascii.dev`, `on.ascii.dev`): same product, stale
names. Use `boat`. Inside a sandbox, agents get Boat's own `boat` skill; this
one is for driving sandboxes from here.

## Access

- Before dispatch, run `env-lines --check` and copy its output into the brief; it resolves tool paths and host limits. If it reports a missing tool, repair the inherited PATH before starting the child.
- The CLI is `boat` (the path printed by `env-lines`) and is already signed in:
  `boat status`. Never run `boat login`, `boat onboard` or an install script;
  if it says signed out, ask the user.
- A sandbox is reachable **only through the CLI** (`exec`, `ssh`, `scp`,
  `forward`). It is not on Tailscale and has no entry in `~/.ssh/config`.
- Always pass the explicit `bx_...` id. `current` and `self` do not work from
  a non-interactive shell here.
- Which sandbox: read `<project>.research/boat.md` (id, purpose, size, what
  secrets it holds). Update it when you create, trim or retire one.

## Commands

| Need | Command |
|---|---|
| State, size, TTL | `boat info <id>` (JSON; fields under `.sandbox`), `boat list` |
| Start / stop | `boat resume <id>`, `boat stop <id>` |
| Short command | `boat exec <id> --timeout 120 -- bash -lc '<cmd>'` (default timeout 30 s) |
| Long job | `boat exec <id> --detach -- bash -lc '<cmd> > ~/job.log 2>&1'` → prints `pid` |
| Wait for it | `boat exec <id> --attach <pid>` as a background Bash command (the harness notifies you); `--status <pid>`, `--kill <pid>` |
| Files | `boat scp ./f <id>:/home/user/f`, `boat scp <id>:/home/user/f ./f` |
| Source | `git bundle create x.bundle <branch>`, `scp` it, `git clone x.bundle` inside: no Git credentials enter the sandbox |
| Plan and hours | `boat limits`, `boat usage <id>`; never quote prices from memory |

`exec` prints one JSON line (`stdout`, `stderr`, exit code). Parse it, for
example `| python3 -c 'import json,sys; d=json.loads(sys.stdin.readline()); print(d["stdout"])'`.

## Gotchas seen here

- **Lazyfs after resume.** Its switch can leave open SQLite files mounted;
  deletes fail with EBUSY. `boat-run` waits up to 1,200 seconds before jobs,
  then reports an infrastructure error. Override with `BOAT_RUN_LAZYFS_TIMEOUT_S`.
- **Nix socket after resume.** The first Nix call after `resume` fails with
  "Permission denied" on the daemon socket. A plain restart can leave the
  socket at mode 0644, and a `chmod 666` alone later gives "Connection refused"
  once a detached job starts. What works (one `exec`): `sudo systemctl stop
  nix-daemon.service nix-daemon.socket; sudo rm -f
  /nix/var/nix/daemon-socket/socket; sudo systemctl start nix-daemon.socket
  nix-daemon.service; sleep 3; sudo chmod 666
  /nix/var/nix/daemon-socket/socket; nix store ping`. Then run detached jobs
  under `setpriv` (below). Source
  `/nix/var/nix/profiles/default/etc/profile.d/nix-daemon.sh` in each `exec`.
- **Capabilities.** `exec` processes carry ambient capabilities that break
  FHS/bubblewrap tools. Wrap detached runs:
  `--detach -- setpriv --ambient-caps -all --inh-caps -all bash -lc '...'`.
- **Nothing survives a stop** except the disk: relaunch services after
  `resume`. The IP changes on each resume.
- **Size.** Boat counts allocated disk; a sandbox past the default limit needs
  `--type large` to resume (2× cost). Trim or `nix-store --gc` instead of
  upsizing, and ask before choosing a paid size.
- **Memory.** Sandboxes have their own RAM (the qex queue is for this host),
  but default size is ~8 GB: one Gradle or emulator job at a time.

## Rules

- **Recover the existing run.** If attachment or command access drops, use
  the saved job or run ID to reattach or check its status before starting
  a replacement. Run follow-up reads in the build's sandbox and checkout.
  Pass the same project shell to the wrapper on follow-up calls.

- **Secrets stay put.** Never copy keys, tokens or signing keystores into a
  sandbox, and never print them, unless the user said so for that sandbox.
  `holdsCreatorLogins` in `info` shows whether account logins are on it; a
  sandbox made with `--no-env` has none.
- **Costs.** Stop a sandbox when the work is done. Create one only when the
  task needs it. Delete stopped sandboxes you created once nothing needs them,
  so they don't pile up. Sandboxes owned by another project or session are
  theirs: check (`boat exec <id> -- ps`) before touching one, and never stop
  one that is busy.

## Disk, starts and credit (owner, 2026-11-18)

- **40 GB cap.** When a sandbox's used disk passes 40 GB, start a fresh one
  from a small saved snapshot and stop the old one. Never save a snapshot over
  40 GB: a 49 GB saved snapshot stopped hydrating (stuck in phase `sysdelta`,
  even `echo` timed out), while a 3 GB one was ready in ~10 s. Keep saved
  snapshots to what runs need: toolchains and package caches, not build
  output, run directories or checkouts.
- **Starts.** New sandboxes use the daily start budget (`boat billing status`:
  `limits.starts.day`). While under 50% of it is used, start fresh sandboxes
  freely and don't spend effort cleaning inside them. From 50% on, reuse your
  sandboxes and clean inside them after each run (old run directories,
  finished build output, temp databases, logs already downloaded), harder past
  ~25 GB used. Always keep at least 50 starts in reserve for the day; reuse or
  wait rather than go below it.
- **Under 20 starts left (owner, 2026-11-21).** A stop-and-resume costs a start,
  so keep your own sandbox up a little longer than usual: let the idle TTL run
  out (or set `--ttl 3600`) instead of stopping right after a job, in case a
  fix or rebuild follows. Weigh that against hours: the credit pack is large
  (check `creditBalanceHours`), so hours are the cheaper thing to burn and
  starts the scarcer. Do not stretch it past the TTL, and still never leave one
  up overnight.
- **Name the sandbox (owner, 2026-11-22).** Project wrappers such as edge's
  `boat-run` have no default sandbox: pass `--sandbox ID` (or set
  `BOAT_SANDBOX`), or `--own`. They refuse other projects' sandboxes, and
  start a stopped one only with `--resume`, because each start uses a launch.
  Put the sandbox ID in every brief that runs Boat.
- **edge's harness takes the runner from config.** edge's
  `test/official_export/harness/run_remote.py` and `tool/guides` read the
  runner from `EDGE_REMOTE_RUNNER`, because the public fork names no host
  tools. Run them as `EDGE_REMOTE_RUNNER=boat-run python3 -I …/run_remote.py
  --sandbox ID --logs DIR -- …`. `boat-run` reads `REMOTE_RUN_LOGS` as well as
  `BOAT_RUN_LOGS`.
- **Size is not a saving (owner, 2026-11-21).** Do not hold back from `large`
  to save money. When a job needs the RAM, or a smaller size would force a
  resize (which costs a start), use `large`.
- **Credit after the plan runs out.** When the plan's included hours are used
  up, starts draw from the prepaid pack or wallet: check `creditBalanceHours`
  and `canStart` in `boat billing status` before calling Boat empty. Plan-hours
  counters alone undercount.
- **Sign-in.** `boat login` starts a new browser sign-in and signs the CLI out
  until it completes. Never run it from an agent; ask the user.

## Spend: cheap by default, fast under a deadline

Plan hours are finite (`boat limits`: `planIncluded.vmHoursRemaining`), a
`large` sandbox bills 2x, and a keepalive bills while nothing runs. Pick the
mode from the situation and say which one you are in.

| | Cheap (default) | Time crunch (owner deadline) |
|---|---|---|
| When | No deadline given | The owner asked for a result by a time |
| Size | `large` whenever the job needs the RAM or the sandbox is already `large`; `default` only for light test iterations on a sandbox that is already `default` | `large` throughout |
| Idle | Sandbox stops itself ~15 min after the last job (`boat-run` sets the idle TTL); stop it explicitly at the end of a batch | Keep it up for the window; still stop it when the deadline work is delivered |
| Runs | Targeted files; batch checks into one run; full suite only at a gate (before pushing a shared branch) | Same targeting; run independent jobs in parallel; start a warm build early |
| Never | Leave a sandbox up overnight, or a 2-hour keepalive for one quick run | Run past the deadline work at `large` "while you are there" |

Check the spend once a session (`boat limits`, `boat usage <id>`) and say it
when the remaining hours will not reach the plan's period end at the current
rate. Shrinking (`boat resume <id> --type default`) needs the data to fit:
trim old run directories and `nix-store --gc` first.
- **Docs.** `https://docs.boat.dev/llms.txt` lists every page; fetch any page
  as `.md`. `boat <command> --help` is authoritative for flags.
