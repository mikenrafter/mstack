"""Serve a shared MCP Apps shell and read self-contained research mock-ups."""

import asyncio
import json
import tempfile
import fcntl
import os
import sqlite3
import stat
from contextlib import closing, contextmanager
from pathlib import Path

from mcp import types
from mcp.server.lowlevel import Server
from mcp.server.lowlevel.helper_types import ReadResourceContents
from mcp.server.stdio import stdio_server

HERE = Path(__file__).resolve().parent
REPOS = Path.home() / "Documents" / "repos"
MAX_BYTES = 5 * 1024 * 1024
URI = "ui://mockup-host/shell"
MIME = "text/html;profile=mcp-app"
PATH_GUIDANCE = f"Use an absolute path to an existing .html file under {REPOS}/*.research/."
HALFWAY_GUIDANCE = (
    "halfway sets when the reviewer's notes are sent before Done: \"off\" for short pages, mock-ups "
    "with few sections, or ones you expect to iterate on quickly; \"on\" for long reviews (sends at "
    "half scroll, or when half the named items are touched on a page that fits); \"auto\" (default) "
    "sends once, at half scroll, only when the page is at least 4x the viewport height."
)
VERSION = {"type": "string"}
FEEDBACK_THROUGH = {"type": "integer", "minimum": 0, "maximum": 2**53 - 1}
STATUS_TEXT = {"type": "string", "maxLength": 100}
STATUS_TABLE = """CREATE TABLE IF NOT EXISTS status (
    path TEXT, version TEXT, text TEXT, through INTEGER,
    PRIMARY KEY (path, version)
)"""
READ_ONLY = types.ToolAnnotations(
    readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False
)
server = Server(
    "mockup-host",
    instructions=(
        "On receiving Mock-up Kit feedback, post an assistant status in one to five words through "
        "set_mockup_status as you start and when progress changes. Pass the submitted path, version, "
        "and feedbackThrough unchanged, even if more feedback may have arrived."
    ),
)


@contextmanager
def open_page(path):
    requested = Path(path)
    if not requested.is_absolute() or requested.suffix != ".html":
        raise ValueError(PATH_GUIDANCE)
    try:
        parts = requested.relative_to(REPOS).parts
    except ValueError:
        raise ValueError(PATH_GUIDANCE) from None
    if len(parts) < 2 or not parts[0].endswith(".research") or ".." in parts:
        raise ValueError(PATH_GUIDANCE)
    try:
        resolved = requested.resolve(strict=True)
    except (OSError, RuntimeError, ValueError):
        raise ValueError(PATH_GUIDANCE) from None
    if not resolved.is_relative_to(REPOS / parts[0]) or resolved.suffix != ".html":
        raise ValueError(PATH_GUIDANCE)

    # Hold directory descriptors and refuse symlinks on each open so a path
    # replaced after resolve() cannot redirect the read across the boundary.
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    try:
        directory = os.open(REPOS, flags)
        try:
            for part in resolved.relative_to(REPOS).parts[:-1]:
                child = os.open(part, flags, dir_fd=directory)
                os.close(directory)
                directory = child
            descriptor = os.open(resolved.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                                 dir_fd=directory)
        finally:
            os.close(directory)
    except OSError:
        raise ValueError(PATH_GUIDANCE) from None
    try:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("Choose a regular .html file.")
        if info.st_size > MAX_BYTES:
            raise ValueError("Choose a .html file of at most 5 MiB.")
        with open(descriptor, "rb", closefd=False) as page:
            yield page
    finally:
        os.close(descriptor)


def schema(required=(), **extra):
    return {
        "type": "object",
        "properties": {"path": {"type": "string"}, **extra},
        "required": ["path", *required],
        "additionalProperties": False,
    }


def status_database():
    state = os.environ.get("XDG_STATE_HOME") or Path.home() / ".local" / "state"
    return Path(state) / "mockup-kit" / "status.sqlite"


def read_status(path, version):
    database = status_database()
    if not database.exists():
        return None
    with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True, timeout=1)) as db:
        row = db.execute(
            "SELECT text, through FROM status WHERE path = ? AND version = ?", (path, version)
        ).fetchone()
    return {"text": row[0], "feedbackThrough": row[1]} if row else None


def write_status(path, version, text, through):
    words = text.split()
    if not 1 <= len(words) <= 5:
        raise ValueError("Use one to five words for the assistant status.")
    database = status_database()
    database.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
    with closing(sqlite3.connect(database, timeout=1)) as db, db:
        db.execute(STATUS_TABLE)
        changed = db.execute("""
            INSERT INTO status (path, version, text, through) VALUES (?, ?, ?, ?)
            ON CONFLICT (path, version) DO UPDATE SET text = excluded.text, through = excluded.through
            WHERE excluded.through >= status.through
        """, (path, version, " ".join(words), through)).rowcount
    return bool(changed)


def state_path(path):
    return Path(path).resolve().with_suffix(".state.json")


def read_state(path, version):
    target = state_path(path)
    try:
        with open(os.open(target, os.O_RDONLY | os.O_NOFOLLOW), encoding="utf-8") as saved:
            return json.load(saved).get(version)
    except FileNotFoundError:
        return None


def write_state(path, version, state):
    target = state_path(path)
    # Multiple kit processes can save different versions of one HTML file.
    with open(os.open(str(target) + ".lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            with open(os.open(target, os.O_RDONLY | os.O_NOFOLLOW), encoding="utf-8") as saved:
                versions = json.load(saved)
        except FileNotFoundError:
            versions = {}
        versions[version] = state
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=target.parent, delete=False) as saved:
                temporary = saved.name
                json.dump(versions, saved, ensure_ascii=False)
                saved.flush()
                os.fsync(saved.fileno())
            os.replace(temporary, target)
        finally:
            if temporary and os.path.exists(temporary):
                os.unlink(temporary)
    return str(target)


@server.list_tools()
async def list_tools():
    return [
        types.Tool(
            name="open_mockup",
            title="Open mock-up",
            description=f"Show a full-screen mock-up launcher with feedback. {PATH_GUIDANCE} {HALFWAY_GUIDANCE}",
            inputSchema=schema(
                title={"type": "string"},
                version={"type": "string"},
                halfway={"type": "string", "enum": ["on", "off", "auto"], "default": "auto",
                         "description": HALFWAY_GUIDANCE},
            ),
            annotations=READ_ONLY,
            _meta={"ui": {"resourceUri": URI, "visibility": ["model"]}},
        ),
        types.Tool(
            name="mockup_page",
            title="Load mock-up HTML",
            description=PATH_GUIDANCE,
            inputSchema=schema(),
            annotations=READ_ONLY,
            _meta={"ui": {"visibility": ["app"]}},
        ),
        types.Tool(
            name="set_mockup_status",
            title="Update mock-up status",
            description=(
                "Post an assistant notice of up to five words beside Feedback and Done. After receiving mock-up "
                "feedback, use its exact path, version, and feedbackThrough so unseen feedback can dim the notice. "
                "Use feedbackThrough 0 for an initial notice before any feedback."
            ),
            inputSchema=schema(required=("version", "text", "feedbackThrough"), version=VERSION,
                               text=STATUS_TEXT, feedbackThrough=FEEDBACK_THROUGH),
            annotations=types.ToolAnnotations(readOnlyHint=False, destructiveHint=False,
                                              idempotentHint=True, openWorldHint=False),
            _meta={"ui": {"visibility": ["model"]}},
        ),

        types.Tool(
            name="save_mockup_state", title="Save review state",
            description="Persist review notes and named tuning state beside the mock-up.",
            inputSchema=schema(required=("version", "state"), version=VERSION,
                               state={"type": "object"}),
            # why: hosts prompt before any non-read-only app call, and the kit autosaves on every
            # tap; the write only touches the review's own state file beside the mock-up (owner,
            # 2026-12-12: "I don't want to have to OK saving the hidden state at all").
            annotations=READ_ONLY,
            _meta={"ui": {"visibility": ["app"]}},
        ),
        types.Tool(
            name="mockup_state", title="Load review state",
            description="Restore review state for this mock-up version.",
            inputSchema=schema(required=("version",), version=VERSION),
            annotations=READ_ONLY, _meta={"ui": {"visibility": ["app"]}},
        ),
        types.Tool(
            name="mockup_status",
            title="Read mock-up status",
            description="Read the assistant notice for this mock-up version.",
            inputSchema=schema(required=("version",), version=VERSION),
            annotations=READ_ONLY,
            _meta={"ui": {"visibility": ["app"]}},
        ),
    ]


@server.call_tool()
async def call_tool(name, args):
    with open_page(args["path"]) as page:
        if name == "save_mockup_state":
            if len(json.dumps(args["state"], ensure_ascii=False).encode()) > MAX_BYTES:
                raise ValueError("Review state exceeds 5 MiB; save a smaller state.")
            target = write_state(args["path"], args["version"], args["state"])
            return [types.TextContent(type="text", text=f"Review state saved: {target}")]
        if name == "mockup_state":
            return [], {"state": read_state(args["path"], args["version"])}
        if name == "open_mockup":
            return [types.TextContent(type="text", text="Mock-up launcher opened.")]
        if name == "mockup_status":
            notice = read_status(args["path"], args["version"])
            return [], {"status": notice}
        if name == "set_mockup_status":
            updated = write_status(args["path"], args["version"], args["text"], args["feedbackThrough"])
            message = "Mock-up status updated." if updated else "The current notice covers newer feedback."
            return [types.TextContent(type="text", text=message)]
        markup = page.read(MAX_BYTES + 1)
    if len(markup) > MAX_BYTES:
        raise ValueError("Choose a .html file of at most 5 MiB.")
    try:
        return [types.TextContent(type="text", text="Mock-up HTML")], {"html": markup.decode("utf-8")}
    except UnicodeDecodeError:
        raise ValueError("Save the .html file as UTF-8 and open it again.") from None


@server.list_resources()
async def list_resources():
    return [types.Resource(name="shell", title="Mock-up launcher", uri=URI, mimeType=MIME)]


@server.read_resource()
async def read_resource(uri):
    if str(uri) != URI:
        raise ValueError(f"Unknown mock-up resource. Read {URI}.")
    html = (HERE / "shell.html").read_text(encoding="utf-8")
    scripts = "".join(
        f"<script>\n{(HERE / name).read_text(encoding='utf-8')}\n</script>"
        for name in ("frame.js", "kit.js")
    )
    return [ReadResourceContents(html.replace("<!-- mockup-kit scripts -->", scripts), MIME)]


async def main():
    async with stdio_server() as (incoming, outgoing):
        await server.run(incoming, outgoing, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
