#!/usr/bin/env python3
"""Minimal stdio LSP client for rust-analyzer refactoring primitives.

Not a library: one process per command, JSON on stdout, standard library only.
Every mutating command is a dry run unless --apply is given, and prints the
edit count per file first. A fresh rust-analyzer boots in 7-14 s; if a Serena
MCP server is already running, call that instead (SKILL.md, "Run the
primitive").

Binary: $RA_BIN, else `rust-analyzer` on PATH. For another server set
LSP_CMD (e.g. `pyright-langserver --stdio`, `dart language-server`) and
LSP_LANG (the languageId: `python`, `dart`); `rename`, `hierarchy` and
`assists` then speak plain LSP. Only the Rust path was exercised in the pilot. Run inside the project's
toolchain shell (`nix develop`, `rustup run`) so rust-analyzer finds cargo.
Set RA_STDERR=1 to see the server's log.

Commands (positions are zero-based line and character, as LSP wants them;
<file> may be relative to <ws>):

  status     <ws>
  rename     <ws> <file> <line0> <char0> <newname> [--apply]
  hierarchy  <ws> <file> <line0> <char0>
  assists    <ws> <file> <line0> <char0> [--end-line N] [--end-char N]
                          [--apply-title "Extract into variable"]
  ssr        <ws> '<pattern> ==>> <replacement>' --file <file> [--parse-only] [--apply]
  probe      <ws>

Example:
  python3 lsp_client.py rename . src/peers.rs 41 7 resolve_session_key
  python3 lsp_client.py rename . src/peers.rs 41 7 resolve_session_key --apply

`ssr` sends `experimental/ssr`. The server advertises an experimental
capability named `ssr`, but `rust-analyzer/ssr` answers "unknown request".
The request needs textDocument, position, selections and query, and returns a
WorkspaceEdit with documentChanges. SSR is partial on chained method calls:
treat the result as a sample, not the full set of sites.

`--apply` refuses an edit that carries file create, rename or delete
operations (Extract Module can); it prints them so you can apply by hand.
"""

import json
import os
import select
import shlex
import shutil
import subprocess
import sys
import time
import urllib.parse


def server_command():
    """The language-server argv: LSP_CMD, else $RA_BIN, else rust-analyzer on PATH."""
    if os.environ.get("LSP_CMD"):
        return shlex.split(os.environ["LSP_CMD"])
    explicit = os.environ.get("RA_BIN")
    if explicit:
        return [explicit]
    found = shutil.which("rust-analyzer")
    if found:
        return [found]
    raise SystemExit("rust-analyzer not found: put it on PATH or set RA_BIN=/path/to/rust-analyzer")


class Client:
    def __init__(self, root):
        self.root = os.path.abspath(root)
        self.name = os.path.basename(self.root) or "workspace"
        stderr = None if os.environ.get("RA_STDERR") == "1" else subprocess.DEVNULL
        self.proc = subprocess.Popen(
            server_command(),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=stderr,
            cwd=self.root,
        )
        self.next_id = 1
        self.notifications = []
        self.server_requests = []
        self.buf = b""
        self.init = {}
        self.lang = os.environ.get("LSP_LANG", "rust")

    # -- framing ---------------------------------------------------------
    def send(self, payload):
        body = json.dumps(payload).encode()
        self.proc.stdin.write(f"Content-Length: {len(body)}\r\n\r\n".encode() + body)
        self.proc.stdin.flush()

    def read_message(self, timeout):
        deadline = time.time() + timeout
        while True:
            msg = self.try_parse()
            if msg is not None:
                return msg
            remaining = deadline - time.time()
            if remaining <= 0:
                return None
            ready, _, _ = select.select([self.proc.stdout], [], [], min(remaining, 1.0))
            if ready:
                chunk = os.read(self.proc.stdout.fileno(), 65536)
                if not chunk:
                    return None
                self.buf += chunk

    def try_parse(self):
        if b"\r\n\r\n" not in self.buf:
            return None
        head, rest = self.buf.split(b"\r\n\r\n", 1)
        length = None
        for line in head.split(b"\r\n"):
            if line.lower().startswith(b"content-length:"):
                length = int(line.split(b":", 1)[1])
        if length is None or len(rest) < length:
            return None
        body, self.buf = rest[:length], rest[length:]
        return json.loads(body)

    # -- protocol --------------------------------------------------------
    def request(self, method, params, timeout=120):
        rid = self.next_id
        self.next_id += 1
        self.send({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
        deadline = time.time() + timeout
        while time.time() < deadline:
            msg = self.read_message(max(0.1, deadline - time.time()))
            if msg is None:
                break
            self.handle(msg)
            if msg.get("id") == rid and ("result" in msg or "error" in msg) and "method" not in msg:
                return msg
        return {"error": {"code": "timeout", "message": f"{method} timed out"}}

    def notify(self, method, params):
        self.send({"jsonrpc": "2.0", "method": method, "params": params})

    def handle(self, msg):
        method = msg.get("method")
        if method and "id" in msg:
            self.server_requests.append(method)
            result = None
            if method == "workspace/configuration":
                result = [None] * len(msg.get("params", {}).get("items", []))
            elif method == "workspace/workspaceFolders":
                result = [{"uri": self.uri(self.root), "name": self.name}]
            self.send({"jsonrpc": "2.0", "id": msg["id"], "result": result})
        elif method:
            self.notifications.append((time.time(), method, msg.get("params")))

    @staticmethod
    def uri(path):
        return "file://" + urllib.parse.quote(os.path.abspath(path))

    # -- lifecycle -------------------------------------------------------
    def start(self):
        self.init = self.request(
            "initialize",
            {
                "processId": os.getpid(),
                "rootUri": self.uri(self.root),
                "capabilities": {
                    "workspace": {"workspaceFolders": True, "configuration": True},
                    "textDocument": {
                        "rename": {"prepareSupport": True},
                        "callHierarchy": {},
                        "codeAction": {"codeActionLiteralSupport": {"codeActionKind": {"valueSet": [
                            "refactor", "refactor.extract", "refactor.inline",
                            "refactor.move", "refactor.rewrite", "quickfix"]}}},
                        "publishDiagnostics": {},
                    },
                    "window": {"workDoneProgress": True},
                    "experimental": {"serverStatusNotification": True},
                },
                "workspaceFolders": [{"uri": self.uri(self.root), "name": self.name}],
            },
            timeout=120,
        )
        self.notify("initialized", {})
        if os.environ.get("LSP_CMD"):
            self.pump(5.0)  # only rust-analyzer reports serverStatus; others get a fixed settle time
        else:
            self.wait_quiescent(180)
        return self.init

    def wait_quiescent(self, timeout):
        """Wait for rust-analyzer's serverStatus `quiescent: true` (index ready)."""
        deadline = time.time() + timeout
        saw_status = False
        while time.time() < deadline:
            msg = self.read_message(max(0.1, deadline - time.time()))
            if msg is None:
                break
            self.handle(msg)
            if "serverStatus" in msg.get("method", ""):
                saw_status = True
                if msg.get("params", {}).get("quiescent"):
                    return True
        return saw_status

    def open(self, path):
        text = open(path, encoding="utf-8").read()
        self.notify("textDocument/didOpen", {"textDocument": {
            "uri": self.uri(path), "languageId": self.lang, "version": 1, "text": text}})
        self.pump(2.0)  # let rust-analyzer apply the open document before queries
        return text

    def pump(self, seconds):
        deadline = time.time() + seconds
        while time.time() < deadline:
            msg = self.read_message(0.2)
            if msg is not None:
                self.handle(msg)

    def stop(self):
        try:
            self.request("shutdown", None, timeout=10)
            self.notify("exit", None)
        except Exception:
            pass
        time.sleep(0.3)
        if self.proc.poll() is None:
            self.proc.kill()


# -- edits ---------------------------------------------------------------
def _uri_path(uri):
    return urllib.parse.unquote(uri[len("file://"):])


def _per_file(edit):
    """Group a WorkspaceEdit's text edits by file URI; collect resource operations."""
    per_file, resource_ops = {}, []
    for uri, edits in (edit.get("changes") or {}).items():
        per_file.setdefault(uri, []).extend(edits)
    for change in edit.get("documentChanges") or []:
        if "textDocument" in change:
            per_file.setdefault(change["textDocument"]["uri"], []).extend(change["edits"])
        else:
            resource_ops.append(change)
    return per_file, resource_ops


def _offset(text, starts, lines, pos):
    """Index into `text` for an LSP position; characters are UTF-16 code units."""
    if pos["line"] >= len(lines):
        return len(text)
    units, idx = 0, 0
    for ch in lines[pos["line"]]:
        if units >= pos["character"] or ch in "\r\n":
            break
        units += 2 if ord(ch) > 0xFFFF else 1
        idx += 1
    return starts[pos["line"]] + idx


def apply_workspace_edit(edit):
    """Apply an LSP WorkspaceEdit's text edits. Returns (touched files, refused resource ops)."""
    per_file, resource_ops = _per_file(edit)
    if resource_ops:
        return [], resource_ops
    touched = []
    for uri, edits in per_file.items():
        path = _uri_path(uri)
        with open(path, encoding="utf-8", newline="") as fh:
            text = fh.read()
        lines = text.splitlines(keepends=True)
        starts = [0]
        for line in lines:
            starts.append(starts[-1] + len(line))
        spans = sorted(
            ((_offset(text, starts, lines, e["range"]["start"]),
              _offset(text, starts, lines, e["range"]["end"]), e["newText"]) for e in edits),
            key=lambda s: s[0], reverse=True)
        for start, end, new in spans:
            text = text[:start] + new + text[end:]
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        touched.append(path)
    return touched, []


def summarize_edit(edit):
    """Edit count per file, plus any file create/rename/delete operations."""
    per_file, resource_ops = _per_file(edit or {})
    return {
        "edits_per_file": {_uri_path(u): len(e) for u, e in per_file.items()},
        "total_edits": sum(len(e) for e in per_file.values()),
        "resource_operations": resource_ops,
    }


def resolve_path(root, path):
    if os.path.isabs(path) or os.path.exists(path):
        return os.path.abspath(path)
    return os.path.abspath(os.path.join(root, path))


def flag(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def emit(obj):
    print(json.dumps(obj, indent=1))


def finish_edit(out, edit, argv):
    """Attach the summary; apply only on --apply."""
    out.update(summarize_edit(edit))
    if "--apply" in argv:
        touched, refused = apply_workspace_edit(edit)
        out["applied"] = touched
        if refused:
            out["refused"] = "edit has file create/rename/delete operations; apply by hand"
    return out


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    cmd, root = argv[1], argv[2]
    if cmd not in ("status", "rename", "hierarchy", "assists", "ssr", "probe"):
        print(__doc__)
        return 2
    client = Client(root)
    t0 = time.time()
    try:
        client.start()
        elapsed = lambda: round(time.time() - t0, 1)  # noqa: E731
        if cmd == "status":
            caps = client.init.get("result", {}).get("capabilities", {})
            emit({"command": "status", "elapsed_s": elapsed(),
                  "server_info": client.init.get("result", {}).get("serverInfo"),
                  "experimental": sorted((caps.get("experimental") or {}).keys()),
                  "server_requests": sorted(set(client.server_requests))})
            return 0
        if cmd == "probe":
            # A capability flag is not a method name: ask the server which spellings answer.
            results = {}
            for method in ("rust-analyzer/ssr", "experimental/ssr", "rust-analyzer/analyzerStatus"):
                resp = client.request(method, {"query": "fn $A($B) ==>> fn $A($B)", "parseOnly": True}, timeout=30)
                err = resp.get("error")
                # -32601 means the method does not exist; any other reply (even a
                # params error) means it does.
                results[method] = "unknown request" if err and err.get("code") == -32601 else "exists"
            emit({"command": "probe", "results": results})
            return 0
        if len(argv) < 4 and cmd != "ssr":
            print(__doc__)
            return 2
        if cmd == "rename":
            path = resolve_path(client.root, argv[3])
            line, char, newname = int(argv[4]), int(argv[5]), argv[6]
            client.open(path)
            resp = client.request("textDocument/rename", {
                "textDocument": {"uri": client.uri(path)},
                "position": {"line": line, "character": char},
                "newName": newname}, timeout=180)
            if "error" in resp:
                emit({"error": resp["error"]})
                return 1
            out = finish_edit({"command": "rename", "newName": newname}, resp["result"], argv)
            out["elapsed_s"] = elapsed()
            emit(out)
            return 0
        if cmd == "hierarchy":
            path = resolve_path(client.root, argv[3])
            line, char = int(argv[4]), int(argv[5])
            client.open(path)
            prep = client.request("textDocument/prepareCallHierarchy", {
                "textDocument": {"uri": client.uri(path)},
                "position": {"line": line, "character": char}}, timeout=120)
            if "error" in prep or not prep.get("result"):
                emit({"error": prep.get("error") or "no call hierarchy item at that position"})
                return 1
            item = prep["result"][0]
            calls = client.request("callHierarchy/incomingCalls", {"item": item}, timeout=120)
            entries = [{
                "from": c["from"]["name"], "kind": c["from"].get("kind"),
                "detail": c["from"].get("detail"), "uri": _uri_path(c["from"]["uri"]),
                "ranges": [r["start"] for r in c.get("fromRanges", [])],
            } for c in calls.get("result") or []]
            emit({"command": "hierarchy", "symbol": item["name"], "kind": item.get("kind"),
                  "detail": item.get("detail"), "incoming": entries, "elapsed_s": elapsed()})
            return 0
        if cmd == "assists":
            path = resolve_path(client.root, argv[3])
            line, char = int(argv[4]), int(argv[5])
            end_line = int(flag(argv, "--end-line", line))
            end_char = int(flag(argv, "--end-char", char))
            title = flag(argv, "--apply-title")
            client.open(path)
            resp = client.request("textDocument/codeAction", {
                "textDocument": {"uri": client.uri(path)},
                "range": {"start": {"line": line, "character": char},
                          "end": {"line": end_line, "character": end_char}},
                "context": {"diagnostics": []}}, timeout=120)
            actions = resp.get("result") or []
            listing = [{"title": a.get("title"), "kind": a.get("kind"), "has_edit": bool(a.get("edit"))}
                       for a in actions]
            out = {"command": "assists", "count": len(listing), "actions": listing, "elapsed_s": elapsed()}
            if title:
                chosen = [a for a in actions if a.get("title") == title]
                if not chosen:
                    out["error"] = f"no action titled {title!r}"
                    emit(out)
                    return 1
                action = chosen[0]
                if not action.get("edit"):
                    action = client.request("codeAction/resolve", action, timeout=120).get("result") or action
                if not action.get("edit"):
                    out["error"] = "action carries no edit"
                    emit(out)
                    return 1
                out["chosen"] = title
                out = finish_edit(out, action["edit"], argv)
            emit(out)
            return 0
        if cmd == "ssr":
            query = argv[3]
            sel_file = flag(argv, "--file")
            if not sel_file:
                raise SystemExit("ssr needs --file <file>: the position and selection anchor")
            path = resolve_path(client.root, sel_file)
            client.open(path)
            lines = open(path, encoding="utf-8").read().split("\n")
            end = {"line": len(lines) - 1, "character": len(lines[-1])}
            params = {
                "textDocument": {"uri": client.uri(path)},
                "position": {"line": 0, "character": 0},
                "selections": [{"start": {"line": 0, "character": 0},
                                "end": end}],
                "query": query,
                "parseOnly": "--parse-only" in argv,
            }
            resp = client.request("experimental/ssr", params, timeout=180)
            if "error" in resp:
                emit({"error": resp["error"]})
                return 1
            change = resp["result"] or {}
            out = {"command": "ssr", "raw_keys": sorted(change.keys()), "elapsed_s": elapsed(),
                   "samples": [{"file": os.path.basename(_uri_path(c["textDocument"]["uri"])),
                                "start": e["range"]["start"], "newText": e["newText"][:120]}
                               for c in change.get("documentChanges") or [] if "textDocument" in c
                               for e in c.get("edits", [])[:3]][:5]}
            emit(finish_edit(out, change, argv))
            return 0
        print(__doc__)
        return 2
    finally:
        client.stop()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
