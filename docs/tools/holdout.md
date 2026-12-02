# Holdout

A holdout is a test the implementing model does not see while it works. When the build loop splits a feature into slices, the model that writes the tests also writes a second set of tests from the same agreed behavior, seals them, and keeps them hidden until the implementation round ends.

## What it replaces

Whether passing the visible tests means the behavior holds across its stated range is a guess. A holdout checks the range with cases the implementer has not seen. The brief tells the implementer that holdouts exist and asks for the behavior across the whole range.

## How the build loop uses it

1. Red writes the holdouts in a scratch directory outside the checkout, alongside the visible tests.
2. `holdout seal` encrypts them with the `age` encryption tool into a file inside the project's research sidecar (`<project>.research/holdouts/`) and deletes the plaintext. A search of the sidecar finds only ciphertext.
3. To run them, red or the orchestrator extracts them into a scratch directory outside the checkout, runs them against the slice, and deletes the directory.
4. The slice brief sets a failed-round limit, two by default. Before the limit, the implementer hears only which behavior or invariant failed. At the limit, retries stop and the orchestrator gives guidance, or releases the cases if the concern bar permits.
5. For a concern bar of 9 or higher, the implementer never sees the holdouts or any output that reveals them.
6. When the slice moves to review, the holdouts are extracted into the checkout as ordinary tests and committed with the slice, whatever the bar. Reviewers see them like any other test. The sealed file stays as the record of what was held back.

Every file is encrypted to a holdout key and to backup recipients, so losing one key does not lose the holdouts. Never delete or rotate the holdout key before resealing every holdout.

## Limits and status

The encryption only stops an agent from reading a file by accident, such as a search that happens to match. It is not a security boundary. An agent that finds the key could decrypt the files, so the brief never mentions where the key is.

Holdouts are hidden for the implementation round only. They cover the cases red thought of, and a defect nobody thought of is not in them.

## Where it lives

[scripts/holdout](../../skills/build-loop/scripts/holdout), with the rules in *[the holdouts reference](../../skills/build-loop/references/holdouts.md)*.
