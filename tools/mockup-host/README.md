# Mock-up host

Mock-up host lets an agent put a full-screen HTML mock-up with element feedback in a T3 Code thread.

The thread shows one **Open** button for each mock-up. **Feedback** lets a reviewer tap elements and leave numbered notes. **Hide notes** collapses the editor and restores the mock-up's normal controls. **Done** sends the unsent notes in one message and returns to the thread after approval.

## Start the server

Register `tools/mockup-host/run-server.sh` as the command for the `mockup-host` stdio MCP server in T3. Use its absolute path. The launcher requires Bash and Nix. Without Nix, point the command at `server.py` using Python with the MCP SDK installed.

Open a new thread after registering the server. T3's agent sessions take their tool list at startup.

## Open a mock-up

Call `open_mockup` with the mock-up's absolute path, title and version.

```json
{
  "path": "/home/mini/Documents/repos/example.research/mockups/settings-v2.html",
  "title": "Settings",
  "version": "v2"
}
```

Use a self-contained UTF-8 `.html` file up to 5 MiB under a top-level `*.research/` directory in the repos folder. Inline CSS and scripts run in a sandboxed preview. Embed any images and fonts the preview needs. Give each revision its own file path so earlier launchers still open the intended version. Full-screen loading needs the launcher’s provider session to be available to T3.

## Feedback and confirmation

T3 receives the current feedback state as model context as you edit. This saves notes silently without starting a turn. The state includes any draft text, the saved notes and their send status. T3 allows 16 KiB for the text and structured state together.

A send always asks for one confirmation. If you decline, **Done** can retry the batch while the app is open. Use **Done** to leave on mobile. T3's native back and close controls can remove the app before it can ask you to send. The kit also saves to localStorage where the host allows it. T3's opaque sandbox can block localStorage, so a recreated app may open without restoring its draft even though T3 received it as model context.

## Tests

With Python and the MCP SDK installed, run `python -m unittest discover -s tools/mockup-host -v` from the repository root.

With Playwright and Chromium installed, run `node --test tools/mockup-host/test_browser.cjs`. The browser tests use a local fake T3 host, including its sandbox and content security policy.

## License

MIT. See [LICENSE](../../LICENSE).
