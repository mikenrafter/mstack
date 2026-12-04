"""Serve a shared MCP Apps shell and read self-contained research mock-ups."""

import asyncio
import os
import stat
from contextlib import contextmanager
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
READ_ONLY = types.ToolAnnotations(
    readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False
)
server = Server("mockup-host")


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


def schema(**extra):
    return {
        "type": "object",
        "properties": {"path": {"type": "string"}, **extra},
        "required": ["path"],
        "additionalProperties": False,
    }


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
    ]


@server.call_tool()
async def call_tool(name, args):
    with open_page(args["path"]) as page:
        if name == "open_mockup":
            return [types.TextContent(type="text", text="Mock-up launcher opened.")]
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
