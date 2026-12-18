# Review declaration hotspots

Install checkset's `changed-decls` before activating this ledger version.
Fix rounds store optional `changed_decls`; old rounds stay readable.
`review-ledger hotspots --repo DIR` ranks declarations by rounds changed,
then added plus deleted lines. `--ledger PATH` selects its repo; `--top N`
defaults to 5; `--json` emits records. Discovery scans all repo/research
`*ledger*.json` files and the selected ledger's directory, filtering by shared repository identity.
Classes include methods' changes. `last` is the latest round number by
collection date, falling back to ledger mtime. Briefs and reviewer handoffs
include the top three. Missing measurements warn and skip.


Discovery also includes the ledger's recorded custom research directory.

Linked worktrees contribute to the main repository's history.
