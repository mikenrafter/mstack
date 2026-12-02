# build-loop reference: threads, continue or start fresh

When a builder or reviewer continues its thread and when it starts a fresh one. It applies to the slice loop
(`slices.md`) and to every delegate (`sol.md`, `quirks.md`). Moved word for word from `slices.md` on 2026-12-02.

## Threads: continue or start fresh (owner, 2026-12-01)

The aim is an implementation flow that makes sense. It is not about saving every token, and it must
not spend extra tokens just because the work is sliced.

**The red↔green slice loop continues its threads.** Red and green run in parallel and hand work back
and forth on every slice, so each one keeps a single thread for the feature: every red slice and its
holdouts in one, every green slice in the other. The orchestrator's steers, the slice handoffs and
the gate fixes arrive in those threads as new messages (`t3_thread_send`), not as new delegates. The
slice log still records each event, so a replacement thread can pick up from it.

**Everything after a review round starts fresh.** Fix rounds after a reviewer get new delegates
briefed from the ledger, the slice logs and the findings. So do the white-box pass and later stack
slices that come after review.

**Reviewers: by provider.** A review round's argument exchange continues the reviewer's thread only
while the reply lands inside the provider's cache window. Otherwise send a fresh delegate with the
prior review and objections pasted in.

| Provider (models) | Cache window | Long-context follow-ups | Slice loop | Reviewer argument within a round | Next review round |
|---|---|---|---|---|---|
| `claudeAgent` (Sonnet, Opus, Fable) | about 1 h | holds up well | continue | continue | continue the same reviewer if under an hour has passed and its context is under ~150k, otherwise fresh |
| `codex` (Sol) | about 5 min (owner, 2026-12-01; not yet measured here) | no quirk logged; it does keep running after a verdict (`quirks.md`) | continue (the decisions held in the thread outweigh a cache re-read) | continue if the reply lands within ~4 min, otherwise fresh | fresh |
| `antigravity` (Neon) | about 3-5 min (measured, `quirks-neon.md`) | needs fresh starts past ~100k | continue only below ~100k context; at that point hand over to a fresh thread briefed from the slice log | continue if the reply lands within ~3 min, otherwise fresh | fresh |

When a continued thread passes its model's context cap, start a fresh one and brief it from files.
Never keep a thread just to save the brief.
