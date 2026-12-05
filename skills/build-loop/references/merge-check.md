# Merge check during hardening

When hardening a change for
merge, run the relevant checks on the prospective merged tree against the
current target branch. Record the target and change SHAs. Recheck after either
moves. If a check fails, compare with the same check on the target SHA. Fix
failures the proposed merge introduces or worsens, including failures caused by
the interaction of the branches. Record failures already present on the target
and leave their repair outside this change. After three fix-and-recheck rounds,
bring any unresolved result to the owner with the failing check and the
comparison. Pilot and structural work keep their existing checks.
