# Estimate calibration

agentpace measures how far its run estimates missed, once a week. The tool reports
evidence; you judge it. Do not change a rule, threshold or keyword list from a number
alone.

## Both hosts
Start the Friday practice digest’s weekly void host-pull delegate without asking (owner, 2026-12-25: "Start without asking").
Without asking covers starting the delegate only; each command still goes through
approval-required. Sudo and command approval prompts on void remain with the owner.
While a sudo prompt waits on void, the delegate waits until the rest of the digest is
ready to deliver. If unanswered then, stop the delegate and count void as unreadable
under the partial-result rule below.
For each weekly Estimates pass, call `orchestrator_capabilities` and `t3_environment_links` to resolve void's
current environment ID and an existing void-side project ID. Do not assume void has an
mstack checkout or project. Do not reuse an expired link or replace it with an SSH-only pull
from nixed: void can SSH into nixed, while nixed cannot SSH into void.
Announce an expired link and any retry to the owner and in the digest's Failures section.
Re-resolve existing links once immediately after finding the expiry; if no usable link remains, declare the pass failed
without waiting. Ask the owner before re-linking. The owner's later relink approval also approves one rerun outside this digest.
Record its result as a dated addendum to that Friday's digest; a retro may reuse it
as that Friday's report. Do not silently retry a delegate or a failed source read.

From the main mstack checkout, run `bin/practice-watch estimates delegate --environment-id <void-id> --local-host void
--project-id <void-project-id> --ssh-host nixed --out <absolute-void-research-path>/estimate-hosts-<date>.json`.
It prints arguments for T3 `delegate_task`; call that tool with those arguments to start
the weekly pull, preserving `runtimeMode: approval-required` and the environment ID.
The CLI prepares the request; it does not start a delegate itself. It embeds a standalone
Python worker using the same collector as `estimates collect`. Void needs only Python 3,
agentpace and SSH on PATH; no mstack clone or practice-watch install is required.

The delegate runs that worker on void. It refreshes each host's agentpace store
and transcript index with `agentpace learn --json`, locally on void and over batch SSH
on nixed, then reads `agentpace calibration --json` on each with one shared cutoff.
The private JSON records per-host run counts, estimates, missing estimates, hand-set
ceilings, unscored runs, source statuses and indexed transcript-file counts. Transcript
file counts cover the index, not just the weekly run window. Absent sources remain
listed; source errors or unreadable hosts leave that host's counts unknown.

Have the delegate return the worker's complete JSON and Markdown host table.
Save the JSON at `mstack.research/practice-watch/estimate-hosts-<date>.json` on nixed
with mode 0600. Include both host rows in **Estimates**, and every failed read in
**Failures**. Keep host rows separate; do not sum possibly mirrored runs across hosts.
If the delegate completes with one unreadable host, keep its successful row and unknown
failed row, plus the Failures entry. Do not run `estimates failure` over that partial result.
If no usable link remains or the delegate produces no usable result,
run `bin/practice-watch estimates failure --local-host void --ssh-host nixed --reason '<what failed>'
--out <dated-file>` on nixed and include its unknown rows. Do not substitute zero.
When no usable link or delegate result is available, still refresh nixed's local Calibration report below if stale;
label it nixed-only beside the unknown host-pull rows, without treating it as a completed
two-host pull.

## Calibration
Here, **scored runs** are completed, non-nested agent runs with usable actuals that
agentpace admits to calibration, excluding usage waits; they may lack an estimate. This differs from scoring
a vigil hold by linking it to exactly one run. **Hand-set ceilings** and **ceiling-only
runs** name the same count: scored runs with a hand-set ceiling but no dispatch estimate,
reported in the **Hand-set ceilings** table referenced in step 4 below.

1. Read the newest `~/Documents/repos/mstack.research/practice-watch/agentpace-calibration-<date>.md`.
   If it is older than 8 days, run `agentpace learn` and then
   `agentpace calibration --since 7d --out <that path with today's date>`, and say so in
   the digest. Treat the file as private: it holds thread ids, transcript paths and vigil labels.
2. Open the top misses. Each row carries a pointer (thread id, transcript path, vigil hold
   and label, plan task). Read enough of the run to say why the estimate missed: unseen scope,
   a wait that was not work, a wrong kind label, or a guessed estimate.
3. Read the drift flags and the "New or thin history" table. A model with little history
   gets a line of its own: how many
   runs it has, how many carried an estimate, and whether to keep falling back on another
   model's history until it has more.
4. Read "Vigil holds". Only holds tied to exactly one run are scored; the rest are listed by
   reason. Many `shared-target` holds mean holds were registered after a batch of dispatches
   (register each right after its own dispatch). Cite coverage, not an impression: say how many
   scored holds finished under their estimate and how many misses a true P80 would give
   (one in five). Holds that carry the estimator's `--meta p50/p80` are scored as that estimate
   (P80 coverage); a hand-typed `--expect-s` with no such meta is reported apart under "Hand-set
   ceilings", never as P80 coverage. If most scored holds are ceilings, the digest's first
   finding is that dispatches are not using `agentpace estimate-run --vigil-meta` and
   `--meta run=<id>`. With few holds, give the count first.
   Show **Missing estimate** as its own count, apart from hand-set ceilings and unscored
   runs: scored runs minus estimate-bearing runs minus ceiling-only runs. Do not label
   a skipped or otherwise unscored run as a missing estimate.
5. Read "How runs were labelled". Many `other` kinds or `unknown` models mean the keyword
   labelling missed those runs; that is evidence for a better way to label, not a reason to
   widen the keyword list.
6. Write an "Estimates" part in the digest: what moved, which misses you opened and what
   each showed, and at most three proposed algorithm or labelling changes, each with the
   evidence (counts, pointers) and what to measure after it. Queue them as proposals for the
   owner. Apply nothing. Open nothing upstream.
7. If the file shows no estimate-bearing runs, say that. Do not infer calibration from
   groups with no estimates.
