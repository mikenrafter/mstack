# Primitives: per-language commands and request shapes

Semantic operations from language servers. Evidence: the vigil pilot
(2026-12-05/06; rust-analyzer 2026-06-01, Serena 2.1.0) and a re-run of the
scripts on a small fixture (2026-12-06). Marked **untested** where nobody on
this project has run it.

Positions are zero-based line and character. `<ws>` is the project root. Run
every command inside the project's toolchain shell (`nix develop`,
`rustup run`, a venv), so the server finds `cargo`, `python` or `dart`.

## Rust: rust-analyzer LSP (first choice)

`scripts/lsp_client.py` speaks to it directly; `RA_BIN` or `rust-analyzer` on
PATH. Cold boot until `serverStatus` reports `quiescent: true`: 7 to 14 s.
Without `cargo` on PATH the server returns `No references found at position`
for a symbol that has references: fix the environment, not the position.

| Operation | Request | Pilot result |
|---|---|---|
| rename | `textDocument/rename` | 6 edits in 5 files, identifiers only |
| callers | `textDocument/prepareCallHierarchy`, then `callHierarchy/incomingCalls` | 3 callers across 3 files, with ranges |
| assists | `textDocument/codeAction` | see below |
| structural replace | `experimental/ssr` | 1 edit, reached inside `assert_eq!` |

Request shapes (JSON-RPC params):

```json
// textDocument/rename
{"textDocument": {"uri": "file:///ws/src/a.rs"},
 "position": {"line": 41, "character": 7}, "newName": "resolve_session_key"}

// textDocument/prepareCallHierarchy -> items; then callHierarchy/incomingCalls
{"item": <first item from prepareCallHierarchy>}

// textDocument/codeAction: a range, empty diagnostics
{"textDocument": {"uri": "file:///ws/src/a.rs"},
 "range": {"start": {"line": 2, "character": 41}, "end": {"line": 2, "character": 55}},
 "context": {"diagnostics": []}}

// experimental/ssr: all four fields are required
{"textDocument": {"uri": "file:///ws/src/a.rs"},
 "position": {"line": 0, "character": 0},
 "selections": [{"start": {"line": 0, "character": 0}, "end": {"line": 9, "character": 0}}],
 "query": "assert_eq!($A.len(), 0) ==>> assert!($A.is_empty())",
 "parseOnly": false}
```

Each mutating result is a `WorkspaceEdit` (`documentChanges`, sometimes
`changes`). Quote its edit count per file before applying.

**Code actions.** At a function definition the pilot saw Change Visibility
and Extract Module; at a call, Insert explicit type, Extract into variable,
Extract into function, and `Inline <name>`. Edits normally arrive with the
action; otherwise send `codeAction/resolve`. Extract Module can create files:
those are resource operations, and `lsp_client.py --apply` refuses them.

```sh
python3 scripts/lsp_client.py assists . src/lib.rs 2 41 --end-char 55
python3 scripts/lsp_client.py assists . src/lib.rs 2 41 --end-char 55 \
    --apply-title "Extract into variable"            # dry run; add --apply
```

**SSR traps.**

- The server advertises an experimental capability named `ssr`, but the
  method is `experimental/ssr`. `rust-analyzer/ssr` answers "unknown
  request". Never guess a method from a capability list; `lsp_client.py
  probe <ws>` tells which spelling exists.
- Without `selections` it fails to deserialize.
- It reaches inside macros, which ast-grep mostly cannot (rules.md).
- It is partial on chained method calls: it matched one of two `len(), 0`
  sites, the other being an `as_array().unwrap()` chain. A sample, not the set.
- Its replacement carries redundant parentheses (`assert!((files).is_empty())`)
  and needs the project's formatter. Rewriting `len() == 0` to `is_empty()` also
  tripped `tq lint` `absence-no-control`: see gate.md.

## Python

**Pyright LSP.** `pyright-langserver --stdio` (npm package `pyright`, MIT).
The same client drives it, **untested by the pilot, run once by this skill's
author**:

```sh
LSP_CMD="pyright-langserver --stdio" LSP_LANG=python \
  python3 scripts/lsp_client.py rename . a.py 0 5 new_name
```

Rename across two files gave 4 edits in 7 s. `codeAction` on a call
expression returned **no** extract or inline actions: Pyright does not offer
them, so there is no verified extract or inline primitive for Python. Do that
step as one hand edit, small and named, and run the gate.

**python-refactor-mcp** (github.com/Jonathangadeaharder/python-refactor-mcp).
MCP bridge over Pyright. The LICENSE file is the MIT text, checked 2026-12-06
(metadata and file agree). Tools: `get_definition`, `get_references`,
`get_hover_info`, `rename_symbol`. `rename_symbol` only returns a plan
(WorkspaceEdit); a second call, `apply_workspace_edit`, writes it. Young
project (last commit seen 2026-05-29): pilot with care. Drive it with
`MCP_CMD="python-refactor-mcp ." python3 scripts/mcp_client.py list .`, then
read each tool's `inputSchema`. If direct Pyright already answers, use that.

## Dart

**dart_pair_mcp** (github.com/chuthuong13492/dart_pair_mcp). MIT, LICENSE
file checked 2026-12-06. Every mutating tool takes `dryRun`, **default true**,
and returns a `diffPreview`; nothing is written until the call passes
`dryRun: false`. Tools: `rename_symbol`, `extract_method`, `extract_widget`,
`extract_repository_interface`, `move_file`, and read-only
`analyze_code_smells`. Limits from its README: `extract_widget` takes one
expression, not a statement range; `extract_method` cannot return several
values; `move_file` rewrites importers. Prefer the compiled binary (the source
needs native sqlite3). **Untested by us:** no Dart toolchain was on the pilot
host. Dry-run first, quote the diff, then apply.

**dart-refactoring-mcp** has no licence. Read it for design and fixtures; never
copy or ship its code.

For rename alone, `LSP_CMD="dart language-server" LSP_LANG=dart` is plain LSP
(untested).

## Serena 2.1.0 (MCP over LSP, any language)

Install: `uv tool install serena-agent`. Facts from the pilot and the
fixture re-run:

- The default `--context claude-code` starts a **two-tool REPL**
  (`initial_instructions`, `serena_repl`). `--agent-interface tools` gives 21
  tools. Check `tools/list` and `scripts/mcp_client.py list <project>`.
- Configure the project once, in the toolchain shell:
  `serena project create --language rust .` An auto-created project can have
  `language_servers: []`; every symbol tool then errors with "No language
  servers available in the manager".
- Run inside the project's toolchain, or the server logs a backtrace at start
  (it still answers; `rust-analyzer` must be on PATH).

| Tool | Parameters (2.1.0) | Pilot |
|---|---|---|
| `find_symbol` | `name_path_pattern`, `relative_path`, `include_body`, `depth`, `include_kinds`, `exclude_kinds`, `substring_matching` | 1 definition, 1.5 s |
| `find_referencing_symbols` | `name_path`, `relative_path`, `include_kinds`, `exclude_kinds` | all 4 files plus the import with context lines, 13.4 s |
| `rename_symbol` | `name_path`, `relative_path`, `new_name` | 4 occurrences in one file, 12 s; writes at once |
| `safe_delete_symbol` | `name_path_pattern`, `relative_path` | listed; not run by us |
| `replace_in_files` | `needle`, `repl`, `mode`, `paths_include_glob`, `dry_run`, `expected_count` | text, not semantic |

`include_kinds` and `exclude_kinds` take LSP SymbolKind **integers**
(5 Class, 6 Method, 11 Interface, 12 Function, 23 Struct), not names.
`rename_symbol`'s message undercounts ("2 changes applied" for 4 edits across
two files in the fixture); count with `git diff --stat`. Parameter names change
between versions: read `inputSchema`.

```sh
python3 scripts/mcp_client.py call . find_referencing_symbols \
  '{"name_path": "resolve_session_key", "relative_path": "src/peers.rs"}'
```

Move and inline exist only behind Serena's paid JetBrains backend: not used.
For those, use rust-analyzer's `Extract Module` and `Inline` assists, or a
hand edit as one named step.

## Upstream projects and licences

We call each as a separate process from the user's installation and bundle
none. Keep these acknowledgements; keep licence texts and copyright notices if
any code is ever copied or shipped.

| Project | Licence | Use |
|---|---|---|
| rust-analyzer | MIT or Apache-2.0 | Rust primitives |
| Serena (SolidLSP part) | GPL-3.0-or-later (MIT) | symbol tools; separate process only |
| Pyright | MIT | Python primitives |
| python-refactor-mcp | MIT | Python MCP bridge |
| dart_pair_mcp | MIT | Dart primitives |
| dart-refactoring-mcp | none | fixtures and design only; no code |
| ast-grep | MIT | structural rules |
| Codemod | Apache-2.0 | TypeScript workflows |
| OpenRewrite / Moderne | Apache-2.0 (Moderne platform is commercial) | recipe model only |

No paid JetBrains backend. Checked 2026-12-06 from each repository's LICENSE
files.
