# Codex-only mode

Enter this mode when the owner asks for Codex only or Vigil reports **2% or less** of Claude’s **weekly** budget remaining. Act before the next dispatch. Cancel active and queued non-Codex delegates through their task handles. Preserve completed work and continue the current phase with Codex.

When Vigil triggers the switch, tell the owner what it reported and send one inbox confirmation with urgency `default`. Set the default to **Continue Codex-only** and offer an override. Continue work immediately. An unanswered or dismissed confirmation keeps Codex-only mode active. An explicit owner override clears it. A budget reset or a new phase does not clear it. An owner-requested switch takes effect directly.

This mode overrides every provider assignment in this skill, including implementation, spec review, mock-up feedback, fidelity checks, and Fable’s review slot. Keep the review checks and bars. Use fresh, independent Codex delegates for review and record the actual model and bundle. If a ledger cannot represent the substitution, record the completed checks and the ledger limitation. If Codex is unavailable, report the blocker and keep the mode active.

Test the boundary with an active Claude delegate. At 2%, cancel it, send the defaulted confirmation, and dispatch only Codex even if the owner stays silent. At 3%, this advisory alone leaves the current mode in place.
