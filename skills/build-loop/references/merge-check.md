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

## Rehearse a claimed rollback

Follow the trigger and door rules in `pr-stacks` §1. Before relying on a two-way
claim, upgrade a disposable, representative fixture with the proposed change.
Follow the proposed rollback steps. Use the previous release to open and read
the upgraded state, perform a normal write and run the relevant access checks. Reapply the proposed change and check
that the promised data, including writes made during the rehearsal, and access
survive. Record versions, fixture, actions and results under Tests in the PR,
including failures and paths left unexercised. If data or access is lost, change
the door claim and describe recovery.

## Compare pin outcomes

When hardening a dependency or lock update, record the exact old/new pins and
lock revisions, identical affected attributes and relevant tests, build host
and system, commands/configuration, and both evaluation/build/test outcomes
with logs. Keep the host and attribute set fixed across sides. If either
changes, mark the comparison incomplete and rerun the missing side.

Old pass/new fail supports an introduced regression; old fail/new fail alone
does not. Inspect whether the new failure differs or worsens. An unevaluable,
unavailable or unrun baseline is unknown, never an introduced regression.
Preserve the baseline error and next diagnostic rather than substituting a
moving branch. This report shape adapts [npb](https://github.com/samestep/npb),
checked 2026-12-12; adopting it does not require installing npb.

## Inspect consumers

At hardening, use the periodic consumer scan in
[Consumer tests](../../adaptive-hardening/references/consumer-tests.md).
Read it in full to select relevant supported usage gaps and preserve provenance.
