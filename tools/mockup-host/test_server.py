import json
import asyncio
import tempfile
import unittest
from functools import wraps
from pathlib import Path
from unittest.mock import patch

from mcp.shared.exceptions import McpError
from mcp.shared.memory import create_connected_server_and_client_session

import server


def mcp_test(test):
    @wraps(test)
    def run(self):
        async def scenario():
            async with create_connected_server_and_client_session(server.server) as client:
                self.client = client
                await test(self)

        asyncio.run(scenario())

    return run


class MockupHostTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())) / "repos"
        self.research = self.root / "project.research"
        self.research.mkdir(parents=True)
        self.enterContext(patch.object(server, "REPOS", self.root))
        self.enterContext(patch.dict("os.environ", {"XDG_STATE_HOME": str(self.root.parent / "state")}))
        self.page = self.research / "research page.html"
        self.markup = '<!doctype html>\r\n<p>Crème 🧪</p><script>window.mockup = 1</script>'
        self.page.write_bytes(self.markup.encode())

    @mcp_test
    async def test_rejects_paths_outside_research(self):
        # why: both the model tool and the app tool accept arbitrary path arguments.
        # catches: checking only the extension or the presence of a .research component.
        outside = self.root.parent / "outside.research"
        nested = self.root / "project" / "nested.research"
        for directory in (outside, nested):
            directory.mkdir(parents=True)
            (directory / "page.html").write_text("secret")
        for path in (outside / "page.html", nested / "page.html", Path("relative.html")):
            for tool in ("open_mockup", "mockup_page"):
                with self.subTest(path=path, tool=tool):
                    result = await self.client.call_tool(tool, {"path": str(path)})
                    self.assertTrue(result.isError)
                    self.assertIn(".research", result.content[0].text)

    @mcp_test
    async def test_rejects_file_and_research_root_symlink_escapes(self):
        # why: a path inside a research folder can name a file outside through a symlink.
        # catches: checking the requested path but never checking its resolved destination.
        outside = self.root.parent / "outside"
        outside.mkdir()
        private = outside / "private.html"
        private.write_text("secret")
        file_link = self.research / "link.html"
        file_link.symlink_to(private)
        folder_link = self.root / "link.research"
        folder_link.symlink_to(outside, target_is_directory=True)
        sibling = self.root / "private"
        sibling.mkdir()
        sibling_page = sibling / "private.html"
        sibling_page.write_text("secret in repos")
        sibling_link = self.research / "sibling.html"
        sibling_link.symlink_to(sibling_page)
        disguised = self.research / "disguised.html"
        private_text = self.research / "private.txt"
        private_text.write_text("private text")
        disguised.symlink_to(private_text)
        for path in (file_link, folder_link / "private.html", sibling_link, disguised):
            with self.subTest(path=path):
                result = await self.client.call_tool("mockup_page", {"path": str(path)})
                self.assertTrue(result.isError)
                self.assertIn(".html", result.content[0].text)

    @mcp_test
    async def test_rejects_non_html_missing_and_non_regular_files(self):
        # why: a .html suffix alone cannot establish that a regular readable file exists.
        # catches: accepting a directory or a missing page at launch.
        text = self.research / "notes.txt"
        text.write_text("notes")
        folder = self.research / "folder.html"
        folder.mkdir()
        for path, error in [(text, ".html"), (folder, "regular .html file"), (self.research / "missing.html", "existing")]:
            with self.subTest(path=path):
                result = await self.client.call_tool("open_mockup", {"path": str(path)})
                self.assertTrue(result.isError)
                self.assertIn(error, result.content[0].text)

    @mcp_test
    async def test_limits_file_bytes_at_five_mib(self):
        # why: the allowed file size is inclusive and measured in bytes.
        # catches: rejecting a file of exactly 5 MiB or accepting one byte beyond it.
        with self.page.open("wb") as page:
            page.truncate(5 * 1024 * 1024)
        arguments = {"path": str(self.page)}
        result = await self.client.call_tool("open_mockup", arguments)
        self.assertFalse(result.isError)
        with self.page.open("ab") as page:
            page.write(b"x")
        for tool in ("open_mockup", "mockup_page"):
            with self.subTest(tool=tool):
                result = await self.client.call_tool(tool, arguments)
                self.assertTrue(result.isError)
                self.assertIn("5 MiB", result.content[0].text)

    @mcp_test
    async def test_list_exposes_model_launcher_and_silent_app_fetch(self):
        # why: T3 reads _meta to mount the shell and annotations to skip the fetch confirmation.
        # catches: crossing model and app visibility or advertising fetch as a writing tool.
        tools = {tool.name: tool for tool in (await self.client.list_tools()).tools}
        self.assertEqual(set(tools), {"open_mockup", "mockup_page", "set_mockup_status", "mockup_status", "mockup_state", "save_mockup_state"})
        self.assertEqual(tools["open_mockup"].meta, {"ui": {
            "resourceUri": "ui://mockup-host/shell", "visibility": ["model"],
        }})
        self.assertEqual(tools["mockup_page"].meta, {"ui": {"visibility": ["app"]}})
        self.assertTrue(tools["open_mockup"].annotations.readOnlyHint)
        self.assertTrue(tools["mockup_page"].annotations.readOnlyHint)
        # catches: an autosave that makes hosts ask before every tap.
        self.assertTrue(tools["save_mockup_state"].annotations.readOnlyHint)

    @mcp_test
    async def test_status_is_versioned_and_older_updates_cannot_replace_it(self):
        # catches: leaking a different version's notice or letting a delayed reply replace a newer one.
        args = {"path": str(self.page), "version": "v1"}

        async def status(version):
            result = await self.client.call_tool("mockup_status", {**args, "version": version})
            return result.structuredContent["status"]

        self.assertIsNone(await status("v1"))
        for text, through in [("Checking the two new notes", 23), ("Still reading the first note", 10)]:
            result = await self.client.call_tool("set_mockup_status", {
                **args, "text": text, "feedbackThrough": through,
            })
            self.assertFalse(result.isError)
        invalid = await self.client.call_tool("set_mockup_status", {
            **args, "text": "This would be six words total", "feedbackThrough": 24,
        })
        self.assertTrue(invalid.isError)
        self.assertEqual(await status("v1"), {"text": "Checking the two new notes", "feedbackThrough": 23})
        self.assertIsNone(await status("v2"))

    @mcp_test
    async def test_open_mockup_declares_halfway_modes(self):
        # why: agents choose the halfway notice from the tool schema alone.
        # catches: dropping an enum value, changing the default, or failing to accept each mode.
        tools = {tool.name: tool for tool in (await self.client.list_tools()).tools}
        halfway = tools["open_mockup"].inputSchema["properties"]["halfway"]
        self.assertEqual(halfway["enum"], ["on", "off", "auto"])
        self.assertEqual(halfway["default"], "auto")
        self.assertIn("short", halfway["description"])
        self.assertNotIn("halfway", tools["open_mockup"].inputSchema["required"])
        for mode in ("on", "off", "auto"):
            with self.subTest(mode=mode):
                result = await self.client.call_tool("open_mockup", {"path": str(self.page), "halfway": mode})
                self.assertFalse(result.isError)

    @mcp_test
    async def test_shell_bundles_the_halfway_modes(self):
        # why: the kit reads halfway from the tool input the shell receives.
        # catches: a shell served without the mode handling.
        shell, = (await self.client.read_resource("ui://mockup-host/shell")).contents
        self.assertIn('halfwayMode', shell.text)
        self.assertIn("4 * viewportHeight", shell.text)

    @mcp_test
    async def test_app_fetch_returns_requested_html_verbatim(self):
        # why: old launchers use their own path and mock-up scripts need the original HTML.
        # catches: a shared last-opened path or conversion of line endings and Unicode.
        other = self.research / "other.html"
        other.write_text("<p>newer mock-up</p>")
        await self.client.call_tool("open_mockup", {"path": str(self.page)})
        await self.client.call_tool("open_mockup", {"path": str(other)})
        result = await self.client.call_tool("mockup_page", {"path": str(self.page)})
        self.assertFalse(result.isError)
        self.assertEqual(result.structuredContent, {"html": self.markup})

    @mcp_test
    async def test_serves_one_shell_with_bundled_scripts(self):
        # why: MCP attaches the advertised HTML resource without adjacent server-side files.
        # catches: publishing JS as a relative dependency or serving the shell for every URI.
        resources = (await self.client.list_resources()).resources
        self.assertEqual([str(resource.uri) for resource in resources], ["ui://mockup-host/shell"])
        response = await self.client.read_resource("ui://mockup-host/shell")
        shell, = response.contents
        self.assertEqual(shell.mimeType, "text/html;profile=mcp-app")
        self.assertIn('id="launcher"', shell.text)
        self.assertIn("ui/initialize", shell.text)
        self.assertIn("function installMockupFeedback()", shell.text)
        self.assertNotIn("<!-- mockup-kit scripts -->", shell.text)
        with self.assertRaisesRegex(McpError, "Unknown mock-up resource"):
            await self.client.read_resource("ui://mockup-host/other")

    @mcp_test
    async def test_review_state_roundtrips_per_version_and_stays_out_of_model_content(self):
        # why: named tuning blobs must survive opaque browser remounts without filling context.
        state = {"path": str(self.page), "version": "v2", "notes": [],
                 "items": {"fit-state": {"named": True, "value": "x" * 20000}}}
        result = await self.client.call_tool("save_mockup_state", {
            "path": str(self.page), "version": "v2", "state": state})
        self.assertFalse(result.isError)
        saved = self.page.with_suffix(".state.json")
        self.assertEqual(json.loads(saved.read_text())["v2"], state)
        other = await self.client.call_tool("save_mockup_state", {
            "path": str(self.page), "version": "v3", "state": {"notes": ["new version"]}})
        self.assertFalse(other.isError)
        loaded = await self.client.call_tool("mockup_state", {"path": str(self.page), "version": "v2"})
        self.assertEqual(loaded.structuredContent["state"], state)
        self.assertLess(len(result.content[0].text.encode()), 300)
