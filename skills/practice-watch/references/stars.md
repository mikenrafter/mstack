# Starred projects

Each digest checks the owner's GitHub stars since the last successful check (`github-stars`
skill) and proposes each newly starred repository once: read a primary source, then give one
idea worth borrowing and one concrete thing to try, linked to the local project or practice it
touches. Check prior proposals and `sources.toml` by the repository's full GitHub name, and record
proposals in the dated digest so later scans skip them (owner, 2026-12-06; moved here 2026-12-23).
A star nominates; add a recurring source only after the owner approves it. If the tracker is
unavailable, say so in the digest and keep the last successful check date.

Every review also has a Stars section listing **every** repository starred in the window, none
glossed over (owner, 2026-12-25: "when I star them and don't immediately install them, this is
when I expect a loop back. At the very least, I should have a list of everything that I starred in
that time and simple buttons such as dig deeper, install. What was this again? Ignore"). Put a
top-level `stars` array in the canonical JSON, one object per star with `id` (`star-<slug>`),
`full_name`, `url`, `starred_at`, `what`, `why` (mark guesses `[speculation]`), `already` (what is
installed or in use), `install_path` (what installing would mean here), `suggested`
(`install`, `dig-deeper` or `ignore`) and `reason`, plus `starsMeta.since`. `render-review.py`
turns each into a card with Ignore preselected and Dig deeper / Install / What was this again?
buttons. On the next pass, act on each choice: dig deeper gets a full read, install a proposed
change, "what was this again?" a short recap.
