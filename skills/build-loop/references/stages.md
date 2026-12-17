# build-loop reference: stages

What pilot, structural and hardening are for, and what each tests. Linked from `scoping.md`.

Stages: pilot → structural → hardening:

What each stage is for, in the owner's words (2026-12-16): "Pilot code, hot mess, and
maintainable. Structural code, much better, has actual design thought. Harden code, should be
pretty damn bulletproof." Hardening "is actually making the code more robust and more maintainable
for a long term."

- **Pilot**: a few cases, opt-in; tests cover the pilot's own cases only (above).
- **Structural**: the owner says go wide. One design check per fix; looser on edge cases. Every
  round scores `SCORE[structure]` against [structure.md](structure.md), with `scripts/structure-scan`
  as evidence.
- **Hardening**: before an upstream PR opens or goes ready, or a project release, review the
  hardening stash at normal bars. Make the existing code and tests sturdier in place: symptom
  tests, catalogue sweeps, pixel/frame tests and edge cases go into the files that own the
  behaviour, and overlap is consolidated (property tests where a rule covers many inputs). Code
  should come out smaller or clearer, not larger by a parallel layer.
- **Stage names stay out of the project.** A file, test, symbol or commit named after a stage
  (`*_hardening_test.dart`, "pilot helper", "(r3)") shows the stage was misread. Reviewers score
  it as a legibility finding, and the fix restructures the change (`phase-name-scan`).
