# Mock-up host

Mock-up host lets an agent put a full-screen HTML mock-up with element feedback in a T3 Code thread.

The thread shows one **Open** button for each mock-up. **Feedback** lets a reviewer tap elements and leave numbered notes. **Hide notes** collapses the editor and restores the mock-up's normal controls. **Done** sends unsent feedback in one message and returns to the thread after approval.

## Start the server

Register `tools/mockup-host/run-server.sh` as the command for the `mockup-host` stdio MCP server in T3. Use its absolute path. The launcher requires Bash and Nix. Without Nix, point the command at `server.py` using Python with the MCP SDK installed.

Open a new thread after registering the server. T3's agent sessions take their tool list at startup.

## Write a mock-up

Write it as an inline demo: the app screen fills the page, with no heading, prose or phone frame
around it. Put controls that exist only for the mock-up (variants, states) inside the screen as
app-style cards, and keep commentary in the reply. To compare variants, add a switch inside the
screen that stays visible while scrolling, rather than placing several screens side by side.

## Open a mock-up

Call `open_mockup` with the mock-up's absolute path, title and version.

```json
{
  "path": "~/Documents/repos/example.research/mockups/settings-v2.html",
  "title": "Settings",
  "version": "v2"
}
```

Use a self-contained UTF-8 `.html` file up to 5 MiB under a top-level `*.research/` directory in the repos folder. Inline CSS and scripts run in a sandboxed preview. Embed any images and fonts the preview needs. Give each revision its own file path so earlier launchers still open the intended version. Full-screen loading needs the launcher’s provider session to be available to T3.

## Feedback and confirmation

The kit saves drafts, notes, scroll progress, and item state beside the HTML file in `<mockup>.state.json`, grouped by version. Named tuning values stay in that file. Model context contains the mock-up pointer and unsent notes; after delivery it shrinks to a pointer with the note count. Click logs and tuning blobs never enter model context. Scroll saves run at most once a second and flush when you leave.

The agent sets `halfway` on `open_mockup`. With `auto` (the default), the kit asks to send a halfway notice when you scroll halfway down a page at least four screens tall, and never on a shorter page. `off` never asks: use it for short pages, mock-ups with few sections, or ones the agent expects to iterate on quickly. `on` also asks on a page that fits on screen once you have interacted with half the named items: use it for long reviews. The notice includes your unsent notes and the saved state file path. **Done** sends any feedback still waiting to be sent. If you decline the halfway notice, **Done** can send that feedback later. T3 returns the mock-up to the thread when it asks for confirmation.

The kit restores drafts, notes, item state, and send status from the state file when T3 recreates the app, including in a sandbox that blocks localStorage. A failed save leaves feedback unsent so you can retry.

## Tests

With Python and the MCP SDK installed, run `python -m unittest discover -s tools/mockup-host -v` from the repository root.

With Playwright and Chromium installed, run `node --test tools/mockup-host/test_browser.cjs`. The browser tests use a local fake T3 host, including its sandbox and content security policy.

## License

MIT. See [LICENSE](../../LICENSE).
