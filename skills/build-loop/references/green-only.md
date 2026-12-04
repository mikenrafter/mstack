# build-loop reference: the green-only slice (pilot, owner 2026-12-04)

Some changes are too simple to need a new test: a rename, a copy change, a swapped constant. Written
red-first, they leave tests that only say "X was removed, Y used instead", and the next change to Y
has to rewrite that test. A green-only slice skips red for such a change.

- Green makes the change and edits any existing test of that logic. It adds no test, normal or hidden.
- At most one per feature, preferably the last slice.
- `slice-size check --green-only --feature F --slice N` rejects a second one, or one that adds tests.
  `slice-size record --green-only` tags it in the slice log.
- Test Quest's `removed-absence` rule still flags any test that only says the old thing is gone.
- Overuse lowers the suite's quality, so the retro counts green-only slices and any bug traced to
  one, and decides whether the pilot stays. It stays out of the diagrams until then.
