#!/usr/bin/env python3
"""Minimal MCP stdio client, built for Serena. One process per command, stdlib only.

Prefer the Serena MCP server your harness already runs. Use this when none is
configured: it starts a fresh `serena start-mcp-server`, which pays the
language-server boot (about 14 s for rust-analyzer) on every command.

Commands (newline-delimited JSON-RPC; output is JSON):

  mcp_client.py list <project>                    # tools/list
  mcp_client.py call <project> <tool> '<json>'    # tools/call
  mcp_client.py raw  <project> <method> '<json>'  # any MCP request

Example:
  python3 mcp_client.py list .
  python3 mcp_client.py call . find_symbol '{"name_path_pattern": "resolve_session_key"}'
  python3 mcp_client.py call . rename_symbol \\
      '{"name_path": "old_name", "relative_path": "src/a.rs", "new_name": "new_name"}'

Binary: $SERENA_BIN, else `serena` on PATH (`uv tool install serena-agent`).
Serena needs a project configured with its language server. Create it once,
inside the project's toolchain shell: `serena project create --language rust .`
(or python, dart). An auto-created project can hold `language_servers: []`,
and every symbol tool then fails with "No language servers available".

Any other MCP stdio server works too: set MCP_CMD to its command line
(e.g. `MCP_CMD="python-refactor-mcp ."`, or a compiled dart_pair_mcp binary).
The command runs with the project as its working directory.
The language server (rust-analyzer, pyright-langserver, dart) is found on
PATH, so run inside the project's toolchain shell. Without cargo on PATH,
rust-analyzer logs a backtrace at start but still answers.

Serena 2.1.0's default `claude-code` context starts a two-tool REPL
(`initial_instructions`, `serena_repl`). This client passes
`--agent-interface tools` (override with SERENA_IFACE) to get the full set:
find_symbol, find_referencing_symbols, rename_symbol, get_symbols_overview,
replace_symbol_body and the rest. Parameter names differ between Serena
versions: run `list` and read each tool's inputSchema before calling.

Serena writes logs to stderr; they are forwarded so a failed start is visible.
"""

import json
import os
import shlex
import shutil
import subprocess
import sys
import threading
import time


def find_serena():
    explicit = os.environ.get("SERENA_BIN")
    if explicit:
        return explicit
    found = shutil.which("serena")
    if found:
        return found
    raise SystemExit("serena not found: `uv tool install serena-agent`, or set SERENA_BIN=/path/to/serena")


def relay_stderr(proc):
    for line in proc.stderr:
        sys.stderr.write(line.decode("utf-8", "replace"))
        sys.stderr.flush()


class Mcp:
    def __init__(self, project):
        if os.environ.get("MCP_CMD"):
            argv = shlex.split(os.environ["MCP_CMD"])
        else:
            argv = [
                find_serena(),
                "start-mcp-server",
                "--project", os.path.abspath(project),
                "--context", os.environ.get("SERENA_CONTEXT", "claude-code"),
                "--transport", "stdio",
                "--enable-web-dashboard", "false",
                "--agent-interface", os.environ.get("SERENA_IFACE", "tools"),
            ]
        self.proc = subprocess.Popen(
            argv,
            cwd=os.path.abspath(project),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        threading.Thread(target=relay_stderr, args=(self.proc,), daemon=True).start()
        self.next_id = 1

    def send(self, payload):
        self.proc.stdin.write((json.dumps(payload) + "\n").encode())
        self.proc.stdin.flush()

    def request(self, method, params, timeout=300):
        rid = self.next_id
        self.next_id += 1
        self.send({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
        deadline = time.time() + timeout
        while time.time() < deadline:
            line = self.proc.stdout.readline()
            if not line:
                raise SystemExit("serena closed stdout")
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                continue
            if "method" in msg and "id" in msg:  # server-to-client request: answer empty
                self.send({"jsonrpc": "2.0", "id": msg["id"], "result": None})
            elif "method" not in msg and msg.get("id") == rid:
                return msg
        raise SystemExit(f"timeout waiting for {method}")

    def notify(self, method, params=None):
        self.send({"jsonrpc": "2.0", "method": method, "params": params or {}})

    def stop(self):
        try:
            self.proc.stdin.close()  # MCP stdio shutdown: close stdin, then terminate
        except Exception:
            pass
        time.sleep(0.5)
        if self.proc.poll() is None:
            self.proc.terminate()
            time.sleep(0.5)
        if self.proc.poll() is None:
            self.proc.kill()


def main(argv):
    if len(argv) < 3 or argv[1] not in ("list", "call", "raw"):
        print(__doc__)
        return 2
    cmd, project = argv[1], argv[2]
    if cmd in ("call", "raw") and len(argv) < 4:
        print(__doc__)
        return 2
    mcp = Mcp(project)
    t0 = time.time()
    try:
        init = mcp.request("initialize", {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "mstack-refactoring", "version": "0"},
        }, timeout=180)
        mcp.notify("notifications/initialized")
        if cmd == "list":
            resp = mcp.request("tools/list", {}, timeout=120)
            tools = resp.get("result", {}).get("tools", [])
            print(json.dumps({"server": init.get("result", {}).get("serverInfo"),
                              "tool_count": len(tools), "tools": [t["name"] for t in tools],
                              "params": {t["name"]: list(t.get("inputSchema", {}).get("properties", {})) for t in tools},
                              "elapsed_s": round(time.time() - t0, 1)}, indent=1))
            return 0
        name = argv[3]
        args = json.loads(argv[4]) if len(argv) > 4 else {}
        if cmd == "call":
            resp = mcp.request("tools/call", {"name": name, "arguments": args}, timeout=600)
        else:
            resp = mcp.request(name, args, timeout=600)
        result = resp.get("result", resp.get("error"))
        print(json.dumps({"command": cmd, "tool": name, "result": result,
                          "elapsed_s": round(time.time() - t0, 1)}, indent=1))
        return 0
    finally:
        mcp.stop()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
