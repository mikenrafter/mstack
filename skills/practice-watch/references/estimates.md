# Estimate calibration

agentpace measures how far its run estimates missed, once a week. The tool reports
evidence; you judge it. Do not change a rule, threshold or keyword list from a number
alone.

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
5. Read "How runs were labelled". Many `other` kinds or `unknown` models mean the keyword
   labelling missed those runs; that is evidence for a better way to label, not a reason to
   widen the keyword list.
6. Write an "Estimates" part in the digest: what moved, which misses you opened and what
   each showed, and at most three proposed algorithm or labelling changes, each with the
   evidence (counts, pointers) and what to measure after it. Queue them as proposals for the
   owner. Apply nothing. Open nothing upstream.
7. If the file shows no estimate-bearing runs, say that. Do not infer calibration from
   groups with no estimates.
