# What pr-size counts

pr-size is a compatibility wrapper for `checkset pr-size`, using checkset's shared
`scripts/core_lines.py` counter. See build-loop `references/line-counts.md` for the rules.
It measures additions from the merge base to HEAD, with two caps per PR and stack layer.
The caps live in [checkset/scripts/pr_size_limits.json](https://github.com/mikenrafter/checkset/blob/main/scripts/pr_size_limits.json).

- **Core: 2,000 credited lines.** Added code lines in source files, minus 1 per 2 added comment
  lines, 1 per 3 added blank lines inside a method or class body, and up to 100 added
  documentation lines (README, `docs/`, `*.md`) 1:1. Data, config and patch files outside test
  directories count in full, without credits (the 2026-12-16 boundary). Deleted lines do not count.
- **Tests: 3,500 SLOC.** Code lines in test files and in co-located test regions (a Rust
  `#[cfg(test)]` module, Python doctest lines), with no credits.
- **Ratio:** test SLOC at least half the credited core. A PR with no core (docs or tests only)
  has none. A refactor-only PR may skip it only with the owner's signoff:
  `pr-size check --refactor-only --signoff "<owner's words>"`, logged for `pr-size report`.

Never counted: test fixture data (data files under a test or fixture directory, patch files under a
test or mutant directory; owner, 2026-12-16), lockfiles, snapshots, generated files (`*.g.dart`,
`*.freezed.dart`, `generated/`) and translation catalogs (ARB, gettext, Apple string catalogs,
Android `res/values*/strings.xml`, JSON/YAML under `locale`, `locales`, `l10n`, `i18n` or
`translations`). Localization adapters are code and count.

Test: 1,900 core lines with 400 comment lines and 150 README lines count as 1,600 core and pass
with 900 test SLOC; with 3,600 test lines the PR fails the test cap; with 700 test SLOC it fails
the ratio; a Rust file with a 300-line `mod tests` adds 300 to tests, not core.
