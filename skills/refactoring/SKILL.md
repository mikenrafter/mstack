---
name: refactoring
metadata:
  emoji: "♻️"
description: >-
  Use when changing the structure of existing code without changing what it
  does: rename, extract function or variable, inline, move, safe delete, or one
  rewrite repeated across many files. Use when choosing a refactoring tool for
  Rust, Python or Dart (TypeScript too), when a proposed cleanup must be judged
  as refactoring or as something else, and before hand-editing a symbol across
  files that a language server could rename. Not for changes that alter
  behavior or tidy code by taste.
---

# refactoring

## 1. What counts

> "Refactoring is very strictly these very small, semantics-preserving,
> behavior-preserving changes that you make. Tiny, tiny steps."
> Martin Fowler, The Pragmatic Engineer, 2026.

A change is a refactoring only if it passes all three tests:

1. **Behavior preserved**, as judged by the tests and the compiler.
2. **One named transformation** per step (rename, extract function, inline,
   move). If you cannot name it, it is not one step.
3. **Composable**: the next step never needs the whole plan in mind.

"Looks cleaner" is not a test. That is rejuvenation: a separate mode with its
own review, never labelled a refactoring and never mixed into a refactoring
commit. A step that fails a test is split, or leaves this skill.

## 2. Layers

```
methods     agent-authored rules (ast-grep, SSR) that name a smell
   | call
primitives  semantic operations from a language server: rename, extract, inline, move
   | return
proposal    a structured edit list, quoted before anything is written
   | accepted only if
gate        tests, lint delta, project formatter (references/gate.md)
```

**Operating rule: a rule calls a primitive. It never reimplements rename,
move or extract.** A text or syntax rewrite does not know scopes, imports or
shadowing; the language server does. Rules find sites and name the move; the
server makes the edit.

## 3. Languages and tools

Order: **Rust, then Python, then Dart.** TypeScript is the mature reference
(`ts-mcp-server`, Codemod) when the repository is TypeScript.

| Language | First choice | Notes |
|---|---|---|
| Rust | rust-analyzer LSP: rename, call hierarchy, code actions, `experimental/ssr` | rename, hierarchy and SSR run on a real repo; assists return edits |
| Python | Pyright LSP rename; python-refactor-mcp | no verified extract or inline |
| Dart | `dart_pair_mcp`, dry run first | not exercised by us; unlicensed `dart-refactoring-mcp` is fixtures only |
| Any | Serena MCP: find, references, rename, safe delete | move and inline need a paid JetBrains backend: not used |

Read `references/primitives.md` in full before running one: it holds the
request shapes, the traps (wrong method names, a missing toolchain, a
two-tool Serena) and each tool's measured behavior.

## 4. Run the primitive

**Prefer the Serena MCP server the harness already runs.** A fresh process
pays a 7 to 14 s language-server boot per call; a running server pays it
once. Check your tool list for `find_symbol` and `rename_symbol` before
spawning anything. With no server, use the stdlib scripts in `scripts/` (this
skill's directory), one process per command, inside the project's toolchain
shell:

```sh
# dry run: prints edit counts per file; add --apply to write
python3 scripts/lsp_client.py rename . src/peers.rs 41 7 resolve_session_key
# Serena, no server running (list first: parameter names vary by version)
python3 scripts/mcp_client.py call . find_symbol '{"name_path_pattern": "resolve_session_key"}'
```

Positions are zero-based. `scripts/README.md` lists every command.

## 5. Proposal discipline

- Start from a clean tree (a commit or stash), so `git diff` is the proposal.
- Before applying, quote the **edit count and the files**. A count that
  surprises you (6 edits where you expected 60, or a file you did not name)
  stops the step.
- Dry-run where offered: `lsp_client.py` without `--apply`, `dart_pair_mcp`
  with `dryRun` left true, python-refactor-mcp's plan before its apply call,
  `replace_in_files` with `dry_run`. Serena's `rename_symbol` writes at once
  and undercounts ("1 changes applied" for 4 edits): check `git diff --stat`.
- A partial primitive is a sample, not the set. SSR found one of two sites; rerun
  until it finds none, then grep for what it cannot see.
- Reformat only with the project's own pinned toolchain, never a different
  formatter from the dev shell.
- A refactor-only PR skips pr-size's test ratio only with the owner's signoff
  (`pr-size check --refactor-only --signoff "<owner's words>"`); the caps still apply.

## 6. Rules

Agent-authored rules (`ast-grep` YAML with `fix`, SSR queries) are the method
layer; read `references/rules.md` before writing one, in particular which
receiver shapes a macro-site pattern can and cannot match. Recipes are named,
versioned objects: borrow OpenRewrite's model, not its Java engine.

## 7. Gate

Read `references/gate.md` before declaring a refactoring done. In short: the
baseline is green first; tests and `tq lint --since <base>` run once per batch
in a clean process tree; **any lint delta is a failure until explained**; the
formatter is the project's.

## 8. Notices

The scripts call binaries the user installed; they bundle and copy no
upstream code. Keep it so. If you ever ship, vendor or copy any of these
tools, keep each licence text and copyright notice and name the project.
Serena is GPL-3.0-or-later (its SolidLSP part is MIT): call it as a separate
process, never import or vendor its code into a repository under another
licence. The table of projects and licences is in `references/primitives.md`.

## References

- `references/primitives.md`: per-language tool commands, exact request shapes, measured behavior, traps and the upstream licence table.
- `references/rules.md`: writing ast-grep rules with fixes, the macro blind spot, Codemod, and borrowing the OpenRewrite recipe model.
- `references/gate.md`: the acceptance gate: baseline, lint delta, project formatter, clean process tree, batching.
