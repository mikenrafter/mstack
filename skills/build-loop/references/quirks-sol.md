# build-loop reference: Sol quirks

Entries for Sol, in the format and under the entry rules of `quirks.md` (field tags there too).
Load this file for any brief to Sol. Moved word for word from `quirks.md` on 2026-12-02.

## Sol (every gpt-*-sol version unless noted)

**Prints its verdict, then keeps running.** A review child writes its `VERDICT:` line, then works
on for hours. The parent waits on a run that has finished in substance.
- Roles: review
- Detect: vigil `item overdue` on a Sol review item.
- Brief line: "End your turn right after the VERDICT line."
- Orchestrator: on the first overdue note, read the child once (`t3_thread_read`, small limit).
  If a `VERDICT:` line is there, take it, record it in the ledger, and `task_cancel` the child.
  Otherwise let it run and check again at `item far overdue`.
- Evidence: tstack issue (practice-watch 2026-11-20, 9–10 h waits five times in one night),
  collective, unverified here. Measure the overdue Sol rounds and the verdicts recovered.
- Field: T late, level 3 (holds a slot and the parent waits). I.

**Builds heavy toolchains wherever it stands.** It runs `nix develop` / `cargo` / `nix build` on
the local host, which filled `/` on nixed (2026-11-19).
- Roles: all
- Brief line: "Heavy builds run on Boat (or qex); keep ≥1 GB free on /."
- Orchestrator: before launching, name the build host in the brief. On a disk-full report,
  `nix-store --gc` and resume, never restart.
- Evidence: own use, 2026-11-19 (usage log).
- Field: S host, level 4 to 5 (filled `/`). I.

**Lacks UX judgement.** It cannot judge whether a screen serves its purpose (owner, 2026-11-28).
- Roles: review
- Orchestrator: never use it as the UI fidelity reviewer (`ui.md`, gate) or to judge a mock-up.
- Field: E on visual judgement. R (another model reviews fidelity).

**Never writes the press release.** This is a role rule, not a quirk (`front.md` §1b).
- Roles: all
- Field: H (role rule).

**Commits fail in T3 sandboxes.** Codex mounts `.git` read-only (`sol.md` §4).
- Roles: all
- Orchestrator: bundle-and-unbundle, as written there.
- Field: H (sandbox). I (bundle route).

**Drops mock-up details on the way to the build.** Elements, states and interactions in a
signed-off mock-up go missing from Sol's implementation (owner, 2026-12-01).
- Roles: green, fix (when: ui)
- Field: S inherit, level 3 to 4.
- Brief line: "Before coding, list every element, state and interaction in the mock-up. Check each
  off in the build, and name any you dropped and why."
- Orchestrator: check the inventory against the build with screenshot pairs (`ui.md`).
- Evidence: owner report, 2026-12-01.

**Ignores written format and look references.** Given a written format or an approved reference,
Sol produces its own version instead (owner, 2026-12-02, two cases in one night). The OpenStrap/edge
#1027 PR body ignored the owner's PR format. The mockup-host kit rebuilt the launcher and colours
from scratch even though an owner-approved hand version was named as the reference; it used
non-existent theme variables, and its behaviour-only tests passed.
- Roles: all (when: format)
- Field: S inherit, level 3 to 4.
- Brief line: "List every rule in <format sources> and every visible property of <reference>, then
  hand back a checklist mapping each one to where your output meets it."
- Orchestrator: give PR bodies, copy and other format-bound text to a non-Sol model. For any look
  Sol builds, add a test that compares it with the reference's computed styles, and compare one pair
  yourself before showing the owner.
- Evidence: owner reports, 2026-12-02 (edge#1027 body; mockup-host kit look).

**Reimplements too eagerly.** It writes new code where existing code already does the job, or
replaces an inherited artifact (owner, 2026-12-01; the standalone-tour case in
`mstack.research/retro/sol-corrections-2026-11-30/audit-c.md`).
- Roles: red, green, fix
- Field: S reuse, level 3.
- Brief line: "Name the existing code that already does this, or say in one line why it cannot be
  reused."
- Orchestrator: count the reimplementations that review pulls back.
- Evidence: owner report, 2026-12-01; the audit above.

**Misreads UI requests.** It builds a different UI change from the one asked for (owner,
2026-12-01).
- Roles: green, fix (when: ui)
- Field: F, plus E visual, level 3.
- Brief line: "Restate the UI change: what moves, what changes, what stays. Confirm it before
  building, with a sketch when layout is involved."
- Orchestrator: the confirmation comes to the orchestrator, who brings anything unclear to the
  owner. Count UI rework rounds per request.
- Evidence: owner report, 2026-12-01.

**Hard to talk to directly.** The owner reports four things: dense, jargon-heavy replies; running
ahead on its own reading of the task; losing earlier decisions and terms; and offering no
recommendation or pushback (owner, 2026-12-01).
- Roles: direct
- Field: F, level 2 to 3 per event.
- Brief lines:
  - "Use the owner's terms (`docs/lexicon.md`) in plain sentences. Define a new term once, or drop it."
  - "State the interpretation you are acting on in one line. Ask before going past what was asked."
  - "Reread the decisions list before you reply. Never reopen a settled decision without new evidence."
  - "Lead with your recommendation and why. Say when an idea is weak."
- Orchestrator: score these from owner restatements, pull-backs, unknown terms and replies that
  list options without picking one.
- Evidence: owner report, 2026-12-01. Design record: `mstack.research/unified-fields/walkthrough.md`.

**Misreads what a build-loop stage is for.** It treats a stage as a label to attach to work, not as
a change to the code's quality. Asked to harden #1178, it added five `*_hardening_test.dart` files at
`a164039c7` and `1b1aba9b5` instead of making the existing code and tests sturdier. Its commit
messages also carry `(r3)`, `S1-S15` and `(Sol r5 P2.5)`. The owner: the naming "is more of a
symptom of misunderstanding what my intent is, and what the intent of the process is ... Adding extra
hardening files, is, something that goes against the entire grain of hardening something"
(owner, 2026-12-16).
- Roles: red, green, fix, direct
- Brief lines:
  - "When asked to do something named by a process term (hardening, retro, pilot, holdout, step
    back, or any term you cannot define from this brief), first read its full definition in the
    skill or lexicon it comes from. Name the file and section you read, and check it is the skill
    the request refers to. If you find no definition, ask before acting." (owner, 2026-12-16:
    "it should double check that it did in fact read the correct skill file")
  - "Hardening makes the existing code sturdier and easier to maintain: fold robustness into the
    files and tests that already own the behaviour. A new file or symbol named after a stage is
    the opposite of hardening."
  - "Name files, tests, symbols and comments for the behaviour they cover. Never use
    build-process words (hardening, red, green, round, pilot, holdout, slice, phase) there.
    Commit messages may name the process phase; spec ids (S1, P2.5, r3, Q-12) go nowhere."
- Detect: `phase-name-scan` on the diff before review (build-loop scripts). A hit is a sign of the
  misunderstanding, so the fix is a rework of the change, not only a rename.
- Orchestrator: a brief that names a stage links its definition (`stages.md`), and the first
  check-in must name the file and section read; a missing or wrong one gets the definition sent
  before work continues. On a scanner hit, send the stage's purpose (`stages.md`) back with the hits and
  ask for the change to be restructured, then rescan.
- Evidence: own use, 2026-12-16 (#1178 at 806fbc656: 5 file names, 3 commit subjects; edge
  feature/step2: model and phase ids in subjects).
- Field: F intent, level 3 (wrong work for the stage, plus legibility and upstream review cost). I.
