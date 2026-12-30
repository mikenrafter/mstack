# mstack for agents and contributors

The human overview is [README.md](README.md). This file is for an agent or a person changing this repository.

## What lives where

| Path | Holds |
|---|---|
| `skills/<name>/SKILL.md` | One skill: frontmatter (`name`, `description`), the rules, and pointers to its `references/` |
| `skills/build-loop/scripts/` | Helper scripts and the tests for the skill text: `review-ledger` (review state and briefs), `bot-triage` (review-bot findings), `ui-brief-check` (fails a UI brief that names no mock-up, original screen or prior pilot), `holdout` (seals and extracts holdout tests) |
| `bin/` | Workflow helpers and hooks, including `publish-scan` and `copy-lint` (measures a Markdown draft against bounds and routes findings to the writing skills; needs `vale` on PATH, its logic is in `bin/copy_lint.py` and its bundled assets in `bin/copy-lint-data/`) |
| `global-instructions.md` | The instructions installed into `~/.claude/CLAUDE.md` and Codex |
| `research/` | Dated research; follow [research/BRIEF.md](research/BRIEF.md) |
| `docs/lexicon.md` | What the project's terms mean (retro versus practice digest, holdout, concern bar, ...). Read it before acting on a term you have not seen defined |

## Editing and installing

- Edit skills here, never an installed copy (`~/.claude/skills`, `~/.codex/skills`); the next install overwrites those.
- phoe-nix consumes a locked `mstack` input and installs these files through its agent-integration scout module. There is no second editable copy there.
- To try an unpublished change, follow `iterating-with-nix` ("Iterating on another repo you also control"). After publishing, run `nix flake update mstack` in the phoe-nix checkout, then `nix-scout update agent-integration` and `nix-scout switch agent-integration`. Never pass `--override-input` to nix-scout.
- A skill that documents a tool and must change in step with it lives in that tool's repository: `qex` (qex), `babeltele` (babeltele).
- `file-pr`, `babysit-pr` and `leaving-pr-comments` come from Theo Browne's [tstack](https://github.com/t3dotgg/tstack); install them from there. To change how one behaves, write the change into an mstack skill, not a copy of theirs. `practice-watch` follows tstack for changes.

## Writing a skill

- Before creating a new skill, sort its prose into repetition, mechanically checkable claims, and judgment. Remove straightforward repetition. A check can miss real failures or flag valid cases; keep the agent check where it covers a meaningful gap. Before removing a duplicate safeguard, show the owner what the tool checks, what it can miss, and what the prose costs.
- Every skill is model-invocable; do not set `disable-model-invocation`.
- Write the description as conditions saying when to invoke it; the model reads it as a prose hook. It must be strict YAML, at most 1,024 characters, with no `<` or `>` (`test_skill_frontmatter.py` checks this).
- `build-loop/SKILL.md` stays under 1,800 words and each of its references under 1,700 (`test_skill_size.py`).
- Before installing an edit that changes a rule, try a read-back: give three fresh agents only the changed text and a concrete situation, ask what they would do, and fix the wording wherever one misreads it. Log it in `mstack.research/skill-readback.md`. This is a pilot over ten edits. Set the pass rule before dispatch. Include a case where the rule’s precondition is absent. For a rule with an archived situation, replay the same case against old and new wording with fresh readers and log improved, same or regressed. Mark cases used to draft the wording as exposed and exclude them from held-out results.
- Show a process change as diagrams before it ships (owner, 2026-12-30): a commit that changes how agents work (a role, model assignment, gate, phase order or approval step) ships only after the owner has seen a mock-up-kit page with a state diagram for every flow it touches, and the ship report links that page. Wording fixes and new references that change no flow are exempt. Example: `mstack.research/model-policy/model-flow-diagrams-v1.html`.
- A skill change the owner asked for may move a golden in `bin/tests/goldens/`; regenerate it with `UPDATE_GOLDENS=1` and say so. Otherwise a golden change needs the owner.

## Helper scripts

They need Python 3 and its standard library; ledger work needs Git, and live bot triage needs an authenticated `gh`. Some hook tests also need Bash, jq and grep. Run from the repository root:

```sh
python3 skills/build-loop/scripts/review-ledger --help          # review state and briefs
python3 skills/build-loop/scripts/bot-triage --help             # review-bot findings
python3 -I -m unittest discover -s skills/build-loop/scripts/tests
python3 -I -m unittest discover -s bin/tests
```

The tests check the helpers and the skill text, not whether the workflow improves software.

A pre-push hook runs the three test suites and blocks the push while one is red. Turn it on once per clone with
`git config core.hooksPath .githooks`.

## Environment assumptions

`build-loop` assumes specific model roles and T3 Code orchestration tools. `boat`, `low-ram-hosts`, `vigil` and `manual-keepalive` describe the owner's environment. The `boat-run` wrapper, qex, NixOS hooks and the usagewindow service are not bundled.

## Rules

- Never open issues, forks, pull requests, discussions or other outreach without the owner's explicit request ([no-unsolicited-upstream](skills/no-unsolicited-upstream/SKILL.md)).
- Before pushing, run `bin/publish-scan`; [publishing-scrub](skills/publishing-scrub/SKILL.md) says what to scrub without asking.
- Keep transcripts, credentials, personal highlights and session handoffs out of this repository.
- Read the matching skill and its companions before applying a workflow. The owner's instructions and the tools at hand decide what can actually run.
- For research, follow [research/BRIEF.md](research/BRIEF.md): date sources, grade evidence and mark unverified claims.
- Keep changes focused and report the checks you actually ran.
