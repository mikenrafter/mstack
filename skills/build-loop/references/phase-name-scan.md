# build-loop reference: phase-name-scan

`scripts/phase-name-scan` forwards to `checkset phase-name-scan` for one compatibility release.
Install checkset on PATH. The wrapper supplies this mstack tree with `--mstack` so vocabulary stays live.

The check scans a git range for build-process words, rollout state, spec ids and agent names that leaked into project text (Sol quirk "Writes process words into the project", `quirks-sol.md`; all models are subject to the rollout-state rule). Run it on every implementation hand-back and before filing any PR.

```sh
python3 -I skills/build-loop/scripts/phase-name-scan --base origin/main
```

Pass `--repo DIR` for another checkout, `--head REV` (or a positional `BASE..HEAD` range), `--spec FILE` (repeatable) for a spec or review ledger, `--allow REGEX` (repeatable) for ad-hoc regex exemptions, `--json` for machine output, or `--list-words` to print the derived lists. Exit codes: `0` clean, `1` hits found, `2` usage or git error. Each hit prints `path:line: <word> (<list>) <text>` (line `0` for file paths).

## What it scans

- Added and renamed file paths (`git diff --diff-filter=AR -M`).
- Added lines in source files that are comments, test names (`test(`, `testWidgets(`, `group(`, `def test_`, `#[test] fn`, `it(`, `describe(`) or string literals inside test names.
- Commit subjects and bodies in the range, for `spec` ids and agent names only (skipping `Test-Phase:` trailers required by `references/phases.md`). Process words and rollout state are allowed in commit text.

Ordinary code identifiers and UI strings are skipped (`Colors.green`, `.round()`, `roundToDouble`, `greenBand`, `"Pilot"`, `"Retry round"`).

## How the three lists are derived

1. **Process words (`process`)** — a small explicit floor plus terms generated live from mstack:
   - `skills/build-loop/SKILL.md` and `skills/build-loop/references/phases.md`: numbered phase/step headings, stage chains (`pilot → structural → hardening`), and script names.
   - `docs/lexicon.md`: bold entries under `## Rituals` and `## Build loop`.
   - `skills/build-loop/scripts/review-ledger`: subcommand verbs parsed from `sub.add_parser(...)` with Python `ast`.
   Unambiguous process terms (such as `hardening`, `holdout`, `dequirk`, `review round`, `nit cull`, `spec gate`, `concern bar`, `practice digest`, `retro`) match standalone. Ambiguous English words (`red`, `green`, `fix`, `pilot`, `phase`, `slice`, `round`, `checkpoint`, generic `review-ledger` verbs) only match in phase/process framing.
2. **Spec ids and agent names (`spec`)**:
   - General standalone shapes: `S\d+`, `N\d+`, `P\d+(\.\d+)?`, `Q-\d+`, `r\d+` / `(r3)`, `slice \d+`, `chunk [A-Z]` (excluding statistical percentiles `P50`–`P99`, `P0`, AWS `S3`, and sleep stages `N1`–`N3` in sleep context).
   - Model/agent names: explicit floor (`Claude`, `Codex`, `Fable`, `GPT`, `Gemini`, `Neon`, `Opus`, `Sol`, `Sonnet`) merged with model entries from `docs/lexicon.md`.
   - `--spec FILE`: ids defined in headings, bullets, tables, `CLAIM(...)`, or JSON/JSONL ledger fields (`id`, `finding_id`, `spec_id`, `slice`, `claim`).
3. **Rollout state (`rollout`)** — text saying how far a change has got rather than what the code does (file comments, test names, and numbered rollout paths; never commit messages):
   - Change labels: parenthetical/bracketed/tagged `trial` or `experiment` (`(trial, Home only)`, `Everything-quiet experiment:`, `this experiment`, `the quiet experiment`, `— EXPERIMENT`), while keeping domain uses legal (`a multi-key trial`, `the simultaneous-H10 experiment`, `a trial comparing detailed logs`, haptic probe trials).
   - Rollout scope: `<Screen> only` in clause-ending/parenthetical position (`(trial, Home only)`, `, Home only.`, `Sleep tab only`), excluding platform/technical qualifiers (`Android only`, `Tests only`) and verb phrases (`Vitals only swaps…`).
   - Provenance and attributions: `adapted/copied/ported from <sha|branch|commit|PR>`, bare commit SHAs in comments (excluding URLs, DOIs, hex literals, colors and BLE UUID prefixes), and `(owner, YYYY-MM-DD)` / `owner YYYY-MM-DD` / `per owner` attributions (excluding `Owner:` state-ownership headers).
   - Temporary/release state and history: `upstream` as release state (`Off by default upstream`, `pending upstream review`), unquoted `for now` (excluding `"Skip for now"`), `not yet <rollout verb>` (excluding runtime states like `not yet valid`), `until … ships/merges` and `until <delivery artifact> lands` (excluding async `until the read lands`), and non-passive `used to <verb>` history narration.

## Overrides

All four overrides apply to `process`, `spec` and `rollout` hits:

1. **Project lexicon (automatic).** If the scanned repo defines a word in `docs/lexicon.md`, `LEXICON.md` or `lexicon.md` at the repo root, that word is allowed automatically for that repo.
2. **Repo config (`.phase-name-scan`).** List project-specific words or rollout rule names not in a lexicon at `<repo>/.phase-name-scan`, one word or phrase per line, with `#` comments.
3. **CLI `--allow <regex>`.** Suppresses hits whose matched word or line matches the regex.
4. **In-file marker.** Put `phase-name-scan: allow <reason>` in a comment on the hit's line or the line directly above it. A bare `phase-name-scan: allow` with no reason is ignored.
