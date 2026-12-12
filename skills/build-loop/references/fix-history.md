# Delivery and fix history

During bugfixes and retros, examine relevant delivery and fix history, including
other contributors' commits. Follow issue, review, release and commit links;
inspect the relevant diffs and verification evidence, not just messages or author
names. Bound the search to the failure or retro sample and state its coverage.

Classify only what the evidence supports:

| Category | Evidence needed |
|---|---|
| Escape | A defect reached a delivered revision; cite that revision and failure evidence. |
| Reopen | The same reported issue was reopened after being treated as resolved. |
| Recurrence | A previously fixed failure or supported failure family appeared again; link both occurrences. |
| Verification gap | The claimed verification missed the relevant behavior or shipped path; cite the claim and the uncovered path. |

Categories can overlap. A reopening after delivery can also be an escape and a
recurrence, with a verification gap when supported. Keep uncertain issue-to-fix,
fix-to-release or recurrence links unknown and say what would resolve them.
Author identity helps locate history; it proves neither cause nor responsibility.
Report the changed behavior and evidence without blame or a scalar activity score.

Use these observations to understand the current bugfix or retro. They add no
generic gate, ordinary-task ritual or change to existing consumer-test practice.
