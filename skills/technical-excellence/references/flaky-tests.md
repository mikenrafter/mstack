# Flaky-test diagnosis

Preserve the failing assertion, exact source/test revisions, command, inputs,
seed, logs, platform and environment before rerunning. A passing rerun does
not explain a failure. Record a category only when evidence supports it;
multiple supported causes can coexist.

| Category | Evidence needed | Next diagnostic when evidence is missing |
|---|---|---|
| Schedule/race | A recorded or gated interleaving reproduces the failure; changing ordering isolates the contested operation. | Capture and replay a failing schedule; inspect synchronization at the divergence. |
| Load | Timeout/resource failure varies with measured host contention under otherwise comparable inputs. Preserve host CPU/run queue, memory pressure, I/O and wall-time observations with timestamps. | Compare controlled quiet/loaded host runs with the same workload and timeout; measure contention rather than infer it from a timeout. |
| Clock/randomness | Fixing or varying a specific clock value, timezone or random seed reproduces the failure. | Record and control those inputs individually. |
| External dependency | Dependency response, outage, version or state explains the failure and a captured response or controlled substitute reproduces it. | Capture the boundary response and dependency identity; compare a controlled local dependency. |
| Unknown/unclassified | Current evidence cannot distinguish causes, or the diagnostic cannot exercise this platform/workload. | Name the unsupported condition and the next concrete diagnostic. |

## RewindVM where supported

Read the [upstream README](https://github.com/fzakaria/rewindvm) and
[deterministic derivations tutorial](https://github.com/fzakaria/rewindvm/blob/main/docs/tutorial-derivations.md)
in full when using RewindVM. Checked 2026-12-12. It records and replays
x86_64 Linux guests with KVM and one virtual CPU. Check architecture, writable
`/dev/kvm`, and `rewind doctor` first. Use a suitable authorized host when the
current host is unsupported; check nested KVM availability before a remote run.
Preserve the command, run ID/export, schedule, divergence step and exact replay
result. Vary schedules while holding other inputs fixed. A failing schedule
supports schedule sensitivity; inspect the cause before calling it a race.

One virtual CPU can expose interleavings but cannot establish absence of bugs
requiring simultaneous multicore execution. Unsupported platforms, devices,
external services or workloads stay unclassified unless another diagnostic
supplies causal evidence. Do not manufacture a RewindVM result.

Keep HOST and VM observations in separate report rows. RewindVM controls virtual
time; host contention can produce a real host timeout that passes in the VM.
A VM pass does not disprove host-load sensitivity. Measure the host under the
original failing conditions, preserving its clock domain and load readings.

## Acceptance exercise

Use a known race with a reproducible schedule and retain its failing replay.
Use a known host-load timeout with timestamped, measured HOST contention and
comparable quiet-host observations. A VM pass leaves that host finding intact.
For an unsupported workload, report unknown/unclassified plus the next
applicable diagnostic. Repeated green runs alone satisfy none of these cases.
