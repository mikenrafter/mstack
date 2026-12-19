<!-- Read the project template and CONTRIBUTING first. Their headings, checkboxes and order take priority. Replace prompts with facts and drop optional blocks that do not apply. -->
<!-- Draft only. Put a plain reason on the first line, above any comments. -->

Door: <one-way or two-way> (<what a revert leaves behind or restores>)
Blast radius: <none, ui, data, api, auth or build> (<what can change>)
<!-- Stacks only. Add a line such as Stack: 3 of 5, after #41. -->

## What it does

<One sentence about what changes for the user.>

<In one to three short paragraphs, explain the problem, its cost and why this approach fits.>

<!-- Optional impact table. Keep only rows that help reviewers check the change. Copy the table outside this comment to use it.

| Area | Impact |
| --- | --- |
| Schema | Versions, migration and backfill |
| Derived outputs | Outputs affected and any algorithm version change |
| Network | Requests, data sent and privacy documentation |
| Locales | Strings and languages affected |
| Goldens | Which reference outputs changed |
| Devices | Where the change was exercised |

-->

## How we got here

<In three to eight lines, cite the mock-ups, pilots, rejected approaches and decisions that shaped this change.>

## Why this door

<In two to five sentences, explain what reverting restores, what it leaves behind and which stored, exported or sent data it affects. For meaningful risk, name shared paths, a rollback trigger and the steps for rollback or recovery.>

## Known limits

<Remaining limits with file and line references.>

<!-- Add Questions for reviewers if there are open questions. -->

<!-- UI changes only. Remove the Media block otherwise. -->
<details>
<summary>Media</summary>

<details>
<summary>Screen and state shown</summary>

<!-- Add a captioned screenshot or GIF of the actual UI. Identify the build and capture method. Mark synthetic data. Show both states if an absent value and zero could be confused. -->

</details>
</details>

<details>
<summary>Review check (10 questions, 30 points)</summary>

If you can answer these at 80% or better (24 of 30 points) correctly, you have probably reviewed it well enough.

<details>
<summary>1. Replace with a question</summary>

<details>
<summary>Hint</summary>

<!-- Link to specific lines on the PR head. -->

</details>
<details>
<summary>Answer</summary>

<!-- Give three specific facts, worth one point each. -->

</details>
</details>

<details>
<summary>2. Replace with a question</summary>

<details>
<summary>Hint</summary>

<!-- Link to specific lines on the PR head. -->

</details>
<details>
<summary>Answer</summary>

<!-- Give three specific facts, worth one point each. -->

</details>
</details>

<details>
<summary>3. Replace with a question</summary>

<details>
<summary>Hint</summary>

<!-- Link to specific lines on the PR head. -->

</details>
<details>
<summary>Answer</summary>

<!-- Give three specific facts, worth one point each. -->

</details>
</details>

<details>
<summary>4. Replace with a question</summary>

<details>
<summary>Hint</summary>

<!-- Link to specific lines on the PR head. -->

</details>
<details>
<summary>Answer</summary>

<!-- Give three specific facts, worth one point each. -->

</details>
</details>

<details>
<summary>5. Replace with a question</summary>

<details>
<summary>Hint</summary>

<!-- Link to specific lines on the PR head. -->

</details>
<details>
<summary>Answer</summary>

<!-- Give three specific facts, worth one point each. -->

</details>
</details>

<details>
<summary>6. Replace with a question</summary>

<details>
<summary>Hint</summary>

<!-- Link to specific lines on the PR head. -->

</details>
<details>
<summary>Answer</summary>

<!-- Give three specific facts, worth one point each. -->

</details>
</details>

<details>
<summary>7. Replace with a question</summary>

<details>
<summary>Hint</summary>

<!-- Link to specific lines on the PR head. -->

</details>
<details>
<summary>Answer</summary>

<!-- Give three specific facts, worth one point each. -->

</details>
</details>

<details>
<summary>8. Replace with a question</summary>

<details>
<summary>Hint</summary>

<!-- Link to specific lines on the PR head. -->

</details>
<details>
<summary>Answer</summary>

<!-- Give three specific facts, worth one point each. -->

</details>
</details>

<details>
<summary>9. Replace with a question</summary>

<details>
<summary>Hint</summary>

<!-- Link to specific lines on the PR head. -->

</details>
<details>
<summary>Answer</summary>

<!-- Give three specific facts, worth one point each. -->

</details>
</details>

<details>
<summary>10. Replace with a question</summary>

<details>
<summary>Hint</summary>

<!-- Link to specific lines on the PR head. -->

</details>
<details>
<summary>Answer</summary>

<!-- Give three specific facts, worth one point each. -->

</details>
</details>

</details>

<!-- If the project has a lexicon and this PR adds or renames a term, include a collapsed New terms block. For each term, show five to seven scenarios with one column per candidate name, the chosen name and the avoid entries. -->
<!-- If this PR adds or changes an ADR, list each on one line in a collapsed Decisions block. -->

<details>
<summary>Journey</summary>

<!-- Oldest first. Link relevant mock-up versions, pilot branches and commits. Show the mock-ups as PNGs or GIFs. Record what each attempt taught, what was ruled out and why, and the owner's decisions with dates. -->

</details>

<details>
<summary>Change size</summary>

| Area | Files | Added | Removed |
| --- | ---: | ---: | ---: |
| Replace with a changed area | | | |
| Total | | | |

<!-- Group by area, such as product code, tests, docs, tools and generated files. In a stack, count this PR alone and link to its own diff. -->

</details>

<details>
<summary>Tests</summary>

<!-- Give commands and conditions such as runner, platform, timezone or fixture. If both base and head ran, give their SHAs and passed, skipped and failed counts. Record rollback rehearsal results, including any loss or unexercised steps. Name devices and paths still untested. -->

</details>

<!-- Add collapsed Provenance where the project welcomes AI work. Check CONTRIBUTING and ask the owner the first time.
Draft it with build-loop's `review-ledger provenance`, which prints the rounds the ledger recorded as they ran,
with each run's executed model. Never rebuild it from memory, thread titles or plan labels: a run titled "Sol"
may have executed another model. Then add the owner's decisions and what each round found and changed.
Follow OpenStrap/edge #754: one line per round, each naming vendor, versioned model and effort ("effort not
recorded" when no record exists), and each review its verdict and scores:

- Implemented by OpenAI GPT-6.1 Sol (reasoning effort high): the original code and tests.
- Review round 1: Anthropic Claude Opus 5.5 (effort high). Verdict CHANGES; scores correctness 7, data safety 6. S2 required ...
- Fix round 1: Anthropic Claude Sonnet 5.5 (effort high). Added ...
- Recheck 1: Anthropic Claude Opus 5.5 (effort high). Verdict APPROVE; scores correctness 9, data safety 9.

`pr-body-check` fails a Provenance without an implementation round and a review round in this form. -->
