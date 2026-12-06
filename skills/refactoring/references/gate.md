# Gate: evidence that behavior was preserved

The gate sits after every proposal. Green tests are necessary, not
sufficient, and the gate must be able to say "insufficient evidence".

## Baseline first

Before the first edit, run the suite on the untouched tree and record the
result. "Tests green" is not evidence for a refactoring while the baseline is
red. The vigil baseline was red on arrival (one flaky concurrency test, then a
second failure under `--test-threads=1`); the pilot repaired it and committed
the repair before refactoring. If you cannot repair it, use a differential
policy: the same failures before and after, named, with the claim worded
that way. A rerun policy for a flake is written down, not assumed.

## The gate

1. **Tests**: the full suite, once per batch of edits, not per edit. A batch is
   a few named steps; a failure then bisects over a handful of edits.
2. **Lint delta**: `tq lint --since <base>` (the project's own linter or
   ratchet where there is no `tq`). **Any delta is a failure until
   explained.** The pilot's SSR rewrite of `assert_eq!(files.len(), 0)` to
   `assert!(files.is_empty())` preserved behavior and kept every test green,
   yet `tq lint` reported `absence-no-control` on the new line and nothing
   on the old. A gate that checked tests alone would have shipped it. The
   pilot reverted that edit. Whether the linter should recognize both forms is
   a question for the linter, not for the refactoring.
3. **Compiler and project checks**: `cargo check` or `cargo clippy`,
   `pyright`, `dart analyze`, whatever the project already runs in CI.
4. **Formatter**: the project's pinned toolchain only. `cargo fmt --all` from
   a nix dev shell rewrote 91 files against vigil's committed style, because
   the repository pins no rustfmt config. If the formatter would touch a file
   you did not edit, stop: revert the format (`git checkout -- .` before
   committing), re-apply the edits and format only the files you changed with
   the project's tool.
5. **Diff review**: `git diff --stat` matches the edit count you quoted in
   the proposal. Identifiers only, for a rename.

## A clean process tree

Some repositories read `/proc` ancestry: vigil's `peers::ancestor_session`
treats a `claude` or `codex` ancestor as a session identity, so two
`notice_e2e` tests failed when run inside an agent session and passed in a
clean tree. The pilot ran the gate as a transient systemd service, so no
`claude` or `codex` process was an ancestor. A form that does this where a
user bus exists (not re-run when this skill was written; it fails without
`DBUS_SESSION_BUS_ADDRESS`):

```sh
systemd-run --user --wait --collect --pipe -- sh -c 'cd <worktree> && cargo test'
```

When a failure appears only inside the session, rerun in a clean tree before
calling it a regression; say which tree each result came from. Send a long
suite through the qex queue on a shared host (qex skill).

## Reporting

State: the base commit, the steps (each one named transformation), the edit
count and files per step, the command and exit status of each gate check, the
tree it ran in, and any lint delta with its explanation. Revert a step the
gate flags rather than loosening the gate. Commit one named transformation per
commit when the owner asks for commits; never combine a refactoring with a
behavior change.
