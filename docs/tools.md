# Tool inventory

Portable line, density, structure, size, phase and naming checks live in
[checkset](https://github.com/mikenrafter/checkset). Install it on PATH; mstack keeps
the existing script paths as wrappers for one release.

Start here to find a tool's purpose, source, installation route and first check.
This is an inventory for people and agents, not a statement that every tool is
installed on every host. Existing [tool explanations](tools/), [skills](../skills/)
and [related projects](../related.md) supply deeper guidance.

## Install and check

mstack is the source for the helpers below. The owner's deployment uses
the private `phoe-nix` repository (`scout-modules/agent-integration`)
and other scout modules. Exact packages and pins live in those modules and
locks. Install with `nix-scout update <module>` then `nix-scout switch <module>`:
`update` copies the module's lock from the phoe-nix `flake.lock`, and `switch`
installs only the modules it names, leaving the others in place (the `nix-scout`
skill, shipped with nix-scout, has the details). Follow
[the installation rules](../global-instructions.md) for publishing, lock updates
and activation. Reading a skill does not install its executable or MCP server.

For a source-only checkout, use the linked script with its declared interpreter
and dependencies; this does not configure hooks, MCP servers or services.
Run `command -v TOOL`, then the listed read-only check before relying on an
installed command. Resolve the path with `readlink -f` on Linux when checking
which deployment supplies it. A help result checks availability; it does not
prove credentials, KVM, device access or end-to-end behavior.

## Helpers owned by mstack

Paths are authoritative sources. The `bin/` wrappers are installed selectively
by agent-integration; skill scripts travel with their whole skill directory.
Python helpers need Python 3; shell scripts need Bash and the commands they use.
The main deployment is Linux/NixOS. Other platforms need dependency checks.

| Tool and source | Purpose | First check and constraints |
|---|---|---|
| [brief-check](../bin/brief-check) | Check a build-loop dispatch header before delegation | `brief-check BRIEF.md` (installed on PATH by phoe-nix agent-integration); header clauses only, Python. |
| [workq](../bin/workq) | Ordered session work and owner inbox | `workq --help`; per-session state, Python. |
| [review-ledger](../skills/build-loop/scripts/review-ledger), [guide](tools/review-ledger.md) | Review phases, bars, findings and briefs | `python3 skills/build-loop/scripts/review-ledger --help`; Git. |
| [bot-triage](../skills/build-loop/scripts/bot-triage) | Classify review-bot findings | `python3 skills/build-loop/scripts/bot-triage --help`; live use needs authenticated `gh`. |
| [holdout](../skills/build-loop/scripts/holdout), [guide](tools/holdout.md) | Seal and release hidden tests | `python3 skills/build-loop/scripts/holdout --help`; preserve the sealed store outside builder access. |
| [ui-brief-check](../skills/build-loop/scripts/ui-brief-check) | Check UI inheritance and capture instructions | `python3 skills/build-loop/scripts/ui-brief-check` (prints usage, exits 2); text structure only. See [look check](tools/look-check.md). |
| [slice-size](../skills/build-loop/scripts/slice-size), [pr-size](../skills/pr-stacks/scripts/pr-size) | Measure change/review size | Run each source with `python3 … --help`; Git history required. |
| [pr-body-check](../skills/pr-stacks/scripts/pr-body-check) | Validate PR description structure | `python3 skills/pr-stacks/scripts/pr-body-check --help`; does not publish. |
| [review-profile](../skills/build-loop/scripts/review-profile), [slot-brief](../skills/build-loop/scripts/slot-brief) | Select evidence-backed review adjustments and role briefs | Run each source with `python3 … --help`; profiles can remain unknown. |
| [dequirk-check](../skills/build-loop/scripts/dequirk-check), [transcript-check](../skills/build-loop/scripts/transcript-check) | Check workflow/model quirks and transcript evidence | Run each source with `python3 … --help`; keep private transcripts outside this repo. |
| [phase-name-scan](../skills/build-loop/scripts/phase-name-scan), [guide](../skills/build-loop/references/phase-name-scan.md) | Scan a git range for leaked build-process words, spec ids and agent names | `python3 -I skills/build-loop/scripts/phase-name-scan --help`; Git history required. |
| [comment-density](../skills/build-loop/scripts/comment-density), [guide](../skills/build-loop/references/line-counts.md) | Readability errors for touched methods and classes whose comment density is outside the owner's band | `python3 -I skills/build-loop/scripts/comment-density --help`; Git history required. |
| [structure-scan](../skills/build-loop/scripts/structure-scan), [guide](../skills/build-loop/references/structure.md) | Caller knowledge p80, repeated call chains and re-declared state as evidence for the structure concern | `python3 -I skills/build-loop/scripts/structure-scan --help` |
| [checkset core-lines](https://github.com/mikenrafter/checkset), [guide](../skills/build-loop/references/line-counts.md) | Shared line counts, credits and test SLOC; compatibility scripts forward to checkset for one release | CLI, JSON |
| [review-maintenance](../skills/adaptive-hardening/scripts/review-maintenance) | Track periodic audit eligibility and completion | `python3 skills/adaptive-hardening/scripts/review-maintenance --help`; reminder integration needs vigil. |
| [publish-scan](../bin/publish-scan) | Check material before public pushes | `publish-scan --help`; follow [publishing-scrub](../skills/publishing-scrub/SKILL.md) for findings. |
| [copy-lint](../bin/copy-lint) | Check prose bounds and route findings | `copy-lint --help`; Python and Vale with bundled assets. |
| [boat-run](../bin/boat-run) | Send build/test work to Boat | `boat-run --help`; Boat credentials, SSH, remote capacity and budget. |
| [rss-guard](../bin/rss-guard) | Protect shared hosts from oversized local work | Read source and [low-ram-hosts](../skills/low-ram-hosts/SKILL.md) before launch; Linux process/resource assumptions. |
| [cap-guard](../bin/cap-guard) | Warn about Claude concurrency caps, block only with owner opt-in | PreToolUse hook; check harness registration and configured mode, not an interactive health command. |
| [tailcook](../bin/tailcook) | Receive large files over Tailscale | `tailcook --help`; Tailscale connectivity. See [tailcook skill](../skills/tailcook/SKILL.md). |
| [practice-watch](../bin/practice-watch) | Maintain practice-watch evidence/workflow | `practice-watch --help`; see [practice-watch skill](../skills/practice-watch/SKILL.md) for connected-source needs. |
| [review renderer](../skills/practice-watch/scripts/render-review.py), [guide](../skills/practice-watch/references/review.md) | Render canonical review cards and reconcile saved decisions across versions | `python3 skills/practice-watch/scripts/render-review.py --help`; installed with the whole skill. Open generated HTML through mock-up kit. |
| [neon-usage](../bin/neon-usage), [antigravity-budget-probe](../bin/antigravity-budget-probe) | Inspect token usage and provider capacity | Inspect source prerequisites first; host/provider-specific observations, unknown is valid. |
| [refactoring clients](../skills/refactoring/scripts/README.md) | LSP/MCP adapters for semantic edits | Read the linked setup; these are library clients, not independent installed commands. |
| [mockup-host](../tools/mockup-host/) | Show versioned HTML and collect feedback | Connected MCP `open_mockup`; Python host packaged by agent-integration. Availability depends on the harness. |

The [hook sources](../bin/) are integration components, not interactive tools:
`workq-hook`, `build-loop-compact-reminder`, `compact-advice-hook`,
`skill-watch-hook`, `vigil-advice-hook`, and `vigil-notices-hook`. Check the
installed harness hook configuration and the matching tests before relying on
them; invoking a hook without its input envelope is not a health check.
`copy_lint.py` and `slice_size.py` implement the public wrappers above.

## Workflow tools from other repositories

The linked upstream or owner fork is the source of truth. Installation through
scout uses the module that declares that package, which may differ by host.
No module name below is a claim of current activation.

| Tool/source | Purpose and installation route | First check and platform limits |
|---|---|---|
| [vigil](https://github.com/mikenrafter/vigil), [guide](tools/vigil.md) | Event waits, reminders and capacity; vigil scout module | `vigil --help`; daemon/MCP access needed for live events. |
| [agentpace](https://github.com/mikenrafter/agentpace), [guide](tools/agentpace.md) | Measured estimates and deliverable plans; agentpace scout module | `agentpace --help`; local timing history affects estimates. |
| [Test Quest](https://github.com/mikenrafter/testquest), [guide](tools/testquest.md) | Test lint, evidence and fault replay; testquest scout module | `tq --help`; language support varies by rule. |
| [qex](https://github.com/mikenrafter/qex) (fork of [stephenc/qex](https://github.com/stephenc/qex)) | Resource-aware command queue; agent-integration or upstream release/Cargo | `qex info`, `qex help agents`; Unix sockets, shared-host claims are not hard limits. |
| [Boat](https://boat.dev), [guide](tools/boat.md) | Remote Linux build/test hosts; official CLI, existing owner account | `boat status`, `boat limits`; remote architecture/KVM availability and paid hours constrain work. |
| [sh-tea](https://github.com/mikenrafter/sh-tea) | Recover pipeline input; agent-integration | `tea --help`; requires captured pipeline evidence. |
| [BabelTele](https://github.com/mikenrafter/babeltele) | Context compression and compaction support; agent-integration | `babeltele --help`; skill is maintained with that repository. |
| [Serena](https://github.com/oraios/serena) | Semantic code navigation/editing; agent-integration MCP | MCP `initial_instructions`; project/language-server support matters. |
| [context-mode](https://www.npmjs.com/package/context-mode) | Keep large outputs out of context; agent-integration MCP/hooks | MCP `ctx_stats` (or another read-only `ctx_*` tool exposed by the harness); verify tool availability and harness hook registration separately. |
| [T3 Code](https://github.com/pingdotgg/t3code) | Agent orchestration and linked environments; t3 scout module | Check installed app and available tools; provider and linked-host support vary. |
| [nix-scout](https://github.com/mikenrafter/nix-scout) | Install and activate scout modules; phoe-nix bootstrap | `nix-scout status`; Nix and the owner's module configuration. |
| [residual](https://github.com/mikenrafter/residual), [paneweft](https://github.com/mikenrafter/paneweft) | Design stressors and code understanding; consult each repository's build/install guide | `command -v residual-cli`, `command -v paneweft`; command names and deployment depend on the selected revision. |
| [kasetto](https://github.com/pivoshenko/kasetto) | Synchronize agent skills/MCP configuration; agent-integration | `kst --help`; inspect configured sources before a sync. |
| [RTK packaging](https://github.com/numtide/llm-agents.nix) | Compact command output through agent hooks; agent-integration hook dependency | `rtk --help` where exposed; verify hook registration separately. |
| [web-ext](https://extensionworkshop.com/documentation/develop/getting-started-with-web-ext/) | Browser-extension development; agent-integration wrapper around the host package | `web-ext --help`; browser/profile requirements depend on the extension. |
| `agy-bridge` and `sudo-secret` (private `phoe-nix`, `scout-modules/agent-integration/bin`) | Harness bridge and credential delivery helpers; agent-integration | Inspect wrapper configuration and available secret tools; avoid invoking credential helpers as health probes. |
| [Weavon](https://github.com/weavon/weavon) | Document conversion; private `phoe-nix` practice-tools module supplies `pandoc` compatibility and `pandoc-original` rollback | Inspect `command -v weavon pandoc pandoc-original` and representative conversions; filters and PDF paths need their own compatibility checks. |
| [Weave](https://github.com/Ataraxy-Labs/weave) | Structural merge tooling; private `phoe-nix` practice-tools module supplies the CLI and explicit driver | `weave --help` and a disposable conflict fixture; grammar and merge configuration constrain coverage. Global merge-driver configuration is separate. |

Git, ripgrep, Python, Bash, jq, gh, Nix, ffmpeg, adb and Tailscale are supporting
dependencies. Install them through the host package configuration or their
upstream platform packages; use `command -v` and a version/help check. Android
build delivery uses the build host's `apk-request` skill and
[android-dev-forks](../skills/android-dev-forks/SKILL.md); credentials and a
configured build host are separate from having an agent skill installed.

## Performance

| Tool/source | Purpose and installation route | First check and limits |
|---|---|---|
| [adbtop](https://github.com/aabolfazl/adbtop) | Android CPU, memory and frame measurements around action markers; private `phoe-nix` practice-tools module, upstream release or `cargo install adbtop`, macOS `brew install aabolfazl/tap/adbtop` | `adbtop --help`, `adbtop devices`; Linux/macOS host with adb and authorized Android device. Metrics vary by Android version/device; retain unsupported reasons. Actual device capture requires its own verification. |
| [vidin](https://github.com/teunlao/vidin), [guide](tools/vidin.md) | Map recordings to timestamped frames; agent-integration with ffmpeg | `vidin --help`, `vidin probe CLIP`; installed wrapper accepts local files. First-use trial remains in [the skill](../skills/vidin/SKILL.md); sampled frames are not lossless goldens. |
| [sloptimize](../skills/sloptimize/SKILL.md) | Two-pass measured optimization with independent fidelity reviews; install the whole mstack skill | Read the skill and frozen run contract; this is a workflow, not an executable. Requires the project's benchmark and capture tools. |
| [RewindVM](https://github.com/fzakaria/rewindvm) | Record/replay timing-sensitive Linux failures; private `phoe-nix` practice-tools module on x86_64, upstream Nix flake/releases available | `rewind doctor`, `rewind pmu status`; x86_64 Linux, accessible KVM, one vCPU. VM time can hide host-load sensitivity; see [flaky-test diagnosis](../skills/technical-excellence/references/flaky-tests.md). |

For sloptimize, freeze workloads, scene/action windows where relevant, primary
metric/unit/direction and bounds, device/host, build mode and run count before
measurement. adbtop reports can complement the frame harness;
they do not replace scene-specific fidelity or correctness checks. Device/network
capture setup is a separate action; follow the upstream instructions before
installing any capture agent.

## Contextual toolbox

[tui-test](https://github.com/microsoft/tui-test) can inspect and assert terminal
state when a CLI exit code misses the displayed behavior. Upstream supplies CLI
releases and language bindings, including `npm install @microsoft/tui-test` and
`pip install tui-test`. Check `tui-test --help` and the upstream runtime/backend
requirements for Linux, macOS or Windows. Keep it project-specific; no global
installation or requirement is implied.

[npb](https://github.com/samestep/npb) compares Nixpkgs build outcomes; upstream
installation is `nix-shell -p npb`, then `npb --help`. The
[hardening adaptation](../skills/build-loop/references/merge-check.md) needs the
comparison method, not a mandatory npb installation. [Crater](https://github.com/rust-lang/crater)
is a Linux/Docker Rust compiler-ecosystem experiment tool. Our
[consumer-test adaptation](../skills/adaptive-hardening/references/consumer-tests.md)
selects local supported-usage fixtures; it does not require deploying Crater.

## Coverage and upkeep

Reviewed 2026-12-12 against tracked `bin/`, skill scripts, `tools/mockup-host`,
existing `docs/tools/`, README tool links and agent-integration packaging.
Update the relevant row when adding or removing a workflow tool. Keep detailed
procedures at their authoritative source. This covers mstack's helpers and named
workflow tools, not every transitive dependency, provider plugin or package on
an owner's machine. Module activation, tool versions and pending package work
require a live host check; those gaps are not inferred from this document.
