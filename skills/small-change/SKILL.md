---
name: small-change
description: Use when sizing a code change or deciding the review depth for a pull request.
metadata:
  emoji: "🤏"
  size: micro
---

# Small change

Count text additions plus deletions against the intended base using `git diff --numstat <base>...HEAD`. Include tests, formatting, and generated text. Mark a diff under 1,000 lines as small automatically. Inspect binary changes separately.

Once applicable automated checks pass, default to one focused review. Check behavior, edge cases, and whether tests cover the diff. Add review if findings warrant it. Follow existing repository review requirements, especially for protected paths, destructive migrations, security, and irreversible changes.

An authorized draft can open while checks run. Treat any failing or pending required check as ineligible for the lighter path. After a follow-up fix, run the checks its scope and repository require. Repeat the full suite when the fix or the repository's rules warrant it.

Test the boundary: 999 changed lines with passing checks qualifies. At 1,000, use regular review. A 20-line protected migration keeps its required review. A 20-line change with a failing required check gets no lighter review.
