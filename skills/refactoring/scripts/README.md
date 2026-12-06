# refactoring scripts

Two stdlib-only Python clients, one process per command, JSON on stdout. They
call binaries you installed; they contain no upstream code. Prefer a Serena
MCP server the harness already runs: a fresh process pays the language-server
boot (7 to 14 s) every time. Run inside the project's toolchain shell.

## lsp_client.py: rust-analyzer (or any LSP server)

Binary: `$RA_BIN`, else `rust-analyzer` on PATH. For another server set
`LSP_CMD` and `LSP_LANG` (`pyright-langserver --stdio` and `python`).

```sh
# one rename: dry run prints edit counts per file, then --apply writes
python3 lsp_client.py rename . src/peers.rs 41 7 resolve_session_key
python3 lsp_client.py rename . src/peers.rs 41 7 resolve_session_key --apply

python3 lsp_client.py hierarchy . src/peers.rs 41 7
python3 lsp_client.py assists . src/lib.rs 2 41 --end-char 55 --apply-title "Extract into variable"
python3 lsp_client.py ssr . 'assert_eq!($A.len(), 0) ==>> assert!($A.is_empty())' --file src/lib.rs
python3 lsp_client.py probe .      # which method spelling the server answers
```

Zero-based line and character. SSR uses `experimental/ssr`, not
`rust-analyzer/ssr`.

## mcp_client.py: Serena (or any MCP stdio server)

Binary: `$SERENA_BIN`, else `serena` on PATH. Once per project:
`serena project create --language rust .`

```sh
python3 mcp_client.py list .       # tool names and their parameters
python3 mcp_client.py call . find_referencing_symbols \
  '{"name_path": "resolve_session_key", "relative_path": "src/peers.rs"}'
```

`MCP_CMD="<command line>"` runs another MCP server in place of Serena.
`SERENA_IFACE` (default `tools`) and `SERENA_CONTEXT` override the Serena
start flags. Serena's `rename_symbol` writes at once; check `git diff --stat`.
