# Review calibration and comment fixups

## Known-clean cases (owner, 2026-12-02; after the Claude Code team)

Keep a few small diffs that passed review with no real finding in `mstack.research/reviewer-calibration/`
(repo, base, head). When a reviewer model or version is new, and otherwise monthly, brief each
reviewer on one as an ordinary round. Every finding it raises there is noise by construction; record
the count per model in `reviewer-profiles.json` beside the ledger outcomes.

## Comment fixups (A7)

Reviewers are review-only except comments. If comments need it, the reviewer
rewrites comments only (no code, no docs), with `unslop` loaded, and lists each
under `COMMENT-FIXUPS:` as `- <file>:<line> <what changed>`. Sol returns a patch
(`.git` is read-only). `round` stores the section; `status` shows it. Check the
patch touches only comments before you apply it. No new round is needed. Comment-only fixups do not count as authorship for R2, so their writer need not go in the next round's `--author` list.

