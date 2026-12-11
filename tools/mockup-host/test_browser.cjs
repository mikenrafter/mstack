"use strict";

const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const { createServer } = require("node:http");
const { join } = require("node:path");
const { after, before, test } = require("node:test");
const { chromium } = require("playwright");

const read = name => readFileSync(join(__dirname, name), "utf8");
const shell = read("shell.html").replace("<!-- mockup-kit scripts -->",
  ["frame.js", "kit.js"].map(name => "<script>\n" + read(name) + "\n</script>").join(""));
const path = require("os").homedir() + "/Documents/repos/demo.research/form.html";
const fixture = `<!doctype html>
<html lang="en"><head><meta name="viewport" content="width=device-width,initial-scale=1">
<style>button { color: rgb(15, 75, 180) }</style>
<script>
  window.addEventListener("DOMContentLoaded", () => {
    document.querySelector("#toggle-sheet").onclick = () => {
      document.querySelector("#sheet").hidden = !document.querySelector("#sheet").hidden;
    };
  });
</script></head>
<body><button id="toggle-sheet">Answer sheet</button>
<section id="sheet" hidden><p>First answer</p><p>Second answer</p></section>
<svg width="240" height="60"><rect id="d1-build" data-name="D1 · card · Build slice" x="0" y="0" width="240" height="60" fill="#333"/>
<text x="20" y="35" data-name="D1 · card · Build slice" data-for="d1-build">Build slice</text></svg>
<span data-name="Section caption">Caption</span><span data-name="Footer">Footer</span>
</body></html>`;
const policy = [
  "default-src 'none'", "script-src 'unsafe-inline'", "style-src 'unsafe-inline'",
  "img-src data: blob:", "font-src data:", "media-src data: blob:", "connect-src 'none'",
  "frame-src blob:", "object-src 'none'", "base-uri 'none'", "form-action 'none'",
].join("; ");

function runHost(args, markup) {
  let frame;
  let mode;
  window.calls = [];
  window.contexts = [];
  window.modelContexts = [];
  window.savedStates = {};
  window.accepted = [];
  window.assistantStatus = null;
  window.decline = false;
  window.failState = false;
  window.inlineOnConfirm = true;
  window.holdContextReplies = false;
  const pendingContexts = new Map();

  function post(payload) {
    frame.contentWindow.postMessage({ jsonrpc: "2.0", ...payload }, "*");
  }

  window.releaseContext = id => {
    window.durableContext = pendingContexts.get(id);
    pendingContexts.delete(id);
    post({ id, result: {} });
  };

  window.mount = (displayMode = "inline", opaque = true, version = args.version, html = markup, halfway = args.halfway) => {
    markup = html;
    mode = displayMode;
    args = { ...args, version, halfway };
    const nextFrame = document.createElement("iframe");
    nextFrame.id = "app";
    if (opaque) nextFrame.sandbox = "allow-scripts allow-forms";
    nextFrame.src = "/shell";
    frame?.remove();
    frame = nextFrame;
    document.body.append(frame);
  };

  window.changeMode = displayMode => {
    mode = displayMode;
    post({ method: "ui/notifications/host-context-changed", params: { displayMode } });
  };

  window.teardown = () => post({ id: "teardown", method: "ui/resource-teardown" });

  window.addEventListener("message", event => {
    if (event.source !== frame.contentWindow || event.data?.jsonrpc !== "2.0") return;
    const { id, method, params } = event.data;
    window.calls.push(event.data);
    switch (method) {
      case "ui/initialize":
        post({ id, result: { hostContext: {
          displayMode: mode,
          theme: "light",
          styles: { variables: { "--color-text-primary": "rgb(1, 2, 3)", "--color-background-primary": "rgb(10, 20, 30)" } },
        } } });
        break;
      case "ui/notifications/initialized":
        post({ method: "ui/notifications/tool-input", params: { arguments: args } });
        break;
      case "tools/call":
        if (params.name === "save_mockup_state") {
          if (window.failState) { post({ id, result: { isError: true } }); break; }
          window.savedStates[params.arguments.version] = params.arguments.state;
          const snapshot = { structuredContent: params.arguments.state };
          window.contexts.push(snapshot);
          pendingContexts.set(id, snapshot);
          if (!window.holdContextReplies) window.releaseContext(id);
          break;
        }
        if (params.name === "mockup_state") {
          post({ id, result: { structuredContent: { state: window.savedStates[params.arguments.version] ?? null } } });
          break;
        }
        post({ id, result: { structuredContent: params.name === "mockup_status"
          ? { status: window.assistantStatus } : { html: markup } } });
        break;
      case "ui/request-display-mode":
        window.changeMode(params.mode);
        post({ id, result: { mode } });
        break;
      case "ui/update-model-context":
        window.modelContexts.push(params);
        post({ id, result: {} });
        break;
      case "ui/message":
        if (window.inlineOnConfirm) window.changeMode("inline");
        if (window.decline) {
          post({ id, error: { code: -32000, message: "Declined by the user." } });
        } else {
          window.accepted.push(params.content[0].text);
          post({ id, result: {} });
        }
        break;
    }
  });
}

let server;
let browser;
let origin;
before(async () => {
  const host = "<!doctype html><style>body{margin:0}iframe{border:0;width:100vw;height:100dvh}</style>" +
    "<script>(" + runHost + ")(" + JSON.stringify({ path, title: "Form", version: "v2" }) + "," +
    JSON.stringify(fixture).replaceAll("<", "\\u003c") + ");</script>";
  server = createServer((request, response) => {
    response.setHeader("Content-Type", "text/html; charset=utf-8");
    if (request.url === "/shell") {
      response.setHeader("Content-Security-Policy", policy);
      response.end(shell);
    } else {
      response.end(host);
    }
  });
  await new Promise(resolve => server.listen(0, "127.0.0.1", resolve));
  origin = "http://127.0.0.1:" + server.address().port;
  browser = await chromium.launch({ executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH });
});

after(async () => {
  await browser?.close();
  await new Promise(resolve => server.close(resolve));
});

async function withHost(run) {
  const page = await browser.newPage({ viewport: { width: 411, height: 750 }, hasTouch: true });
  page.setDefaultTimeout(5_000);
  try {
    await page.goto(origin);
    await run(page, page.frameLocator("#app"), page.frameLocator("#app").frameLocator("#mockup"));
  } finally {
    await page.close();
  }
}

function waitForContext(page, predicate) {
  return page.waitForFunction("window.contexts.length > 0 && (" + predicate +
    ")(window.contexts.at(-1).structuredContent)");
}

test("assistant status dims after two feedback items and refreshes in place", async () => {
  // catches: counting navigation as feedback, dimming one item early, or requiring a reopen to refresh.
  await withHost(async (page, app, preview) => {
    const proof = process.env.MOCKUP_STATUS_EVIDENCE;
    await page.evaluate(() => {
      window.assistantStatus = { text: "Checking the new review notes", feedbackThrough: 0 };
    });
    await mountTelemetry(page, app,
      '<details><summary>Context</summary><p>Details</p></details>' +
      '<label>One <select data-name="First"><option>A</option><option>B</option></select></label>' +
      '<label>Two <select data-name="Second"><option>A</option><option>B</option></select></label>',
      true, "off");
    const status = app.locator("#assistant-status");
    await status.waitFor({ state: "visible" });
    assert.ok((await status.boundingBox()).x < (await app.locator("#toggle").boundingBox()).x);
    const currentColor = await status.evaluate(node => getComputedStyle(node).color);
    if (proof) await page.screenshot({ path: join(proof, "current-411.png") });
    await preview.locator("summary").click();
    await preview.getByLabel("One").selectOption("B");
    await waitForContext(page, state => state.feedbackMarks?.length === 1);
    assert.equal(await status.evaluate(node => node.classList.contains("stale")), false);
    await preview.getByLabel("Two").selectOption("B");
    await app.locator("#assistant-status.stale").waitFor();
    assert.notEqual(await status.evaluate(node => getComputedStyle(node).color), currentColor);
    if (proof) await page.screenshot({ path: join(proof, "stale-411.png") });
    await page.evaluate(() => {
      window.assistantStatus = {
        text: "Both decisions are now recorded",
        feedbackThrough: window.contexts.at(-1).structuredContent.feedbackMarks.at(-1),
      };
    });
    await app.getByText("Both decisions are now recorded", { exact: true }).waitFor();
    assert.equal(await status.evaluate(node => node.classList.contains("stale")), false);
    if (proof) await page.screenshot({ path: join(proof, "updated-411.png") });
  });
});

test("full screen paints the host theme's background behind the mock-up", async () => {
  // why: the owner saw a white page in full screen; the frame had no background and no colour scheme.
  // catches: a transparent or default-white mock-up document, or a shell without the theme background.
  await withHost(async (page, app, preview) => {
    await page.evaluate(() => window.mount());
    await app.getByRole("button", { name: "Open Form v2 ⤢" }).tap();
    await preview.locator("body").waitFor();
    assert.equal(await preview.locator("body").evaluate(body => getComputedStyle(body).backgroundColor), "rgb(10, 20, 30)");
    assert.equal(await app.locator("body").evaluate(body => getComputedStyle(body).backgroundColor), "rgb(10, 20, 30)");
  });
});

async function leaveNote(app, target, text) {
  await target.tap();
  await app.locator("#note").fill(text);
  await app.getByRole("button", { name: "Add note" }).tap();
}

test("opaque shell runs the mock-up, pins two targets, and retries a refused send once", async () => {
  // why: model context must hold every note while a refused message leaves the batch unsent.
  // catches: the preview consuming feedback taps or a mode change opening a duplicate confirmation.
  await withHost(async (page, app, preview) => {
    await page.evaluate(() => window.mount());
    const launch = app.getByRole("button", { name: "Open Form v2 ⤢" });
    await launch.waitFor();
    assert.equal(await launch.evaluate(button => getComputedStyle(button).color), "rgb(1, 2, 3)");
    await page.waitForFunction(() => window.calls.some(call =>
      call.method === "ui/notifications/size-changed" && call.params.height > 0));
    assert.equal(await page.evaluate(() => window.calls.some(call => call.method === "tools/call" && call.params.name === "mockup_page")), false);
    assert.equal(await app.locator("html").evaluate(() => {
      try { void localStorage.length; return "available"; } catch (error) { return error.name; }
    }), "SecurityError");
    await launch.tap();

    const openSheet = preview.getByRole("button", { name: "Answer sheet" });
    await openSheet.tap();
    const secondAnswer = preview.getByText("Second answer");
    await secondAnswer.waitFor();
    assert.equal(await openSheet.evaluate(button => getComputedStyle(button).color), "rgb(15, 75, 180)");

    await app.getByRole("button", { name: "Feedback" }).tap();
    await leaveNote(app, openSheet, "Make the title shorter.");
    assert.equal(await secondAnswer.isVisible(), true);
    await preview.getByLabel("Feedback note 1").waitFor();

    await secondAnswer.tap();
    await app.locator("#note").fill("This answer needs a source.");
    await waitForContext(page, state => state.draft === "This answer needs a source." && state.notes.length === 1);
    await app.getByRole("button", { name: "Add note" }).tap();
    await preview.getByLabel("Feedback note 2").waitFor();
    await waitForContext(page, state => state.notes.length === 2);
    const saved = await page.evaluate(() => window.contexts.at(-1));
    const expected = [
      { number: 1, path, version: "v2", elementPath: "#toggle-sheet", snippet: "Answer sheet",
        viewportWidth: 411, text: "Make the title shorter.", sent: false },
      { number: 2, path, version: "v2", elementPath: "#sheet > p:nth-of-type(2)", snippet: "Second answer",
        viewportWidth: 411, text: "This answer needs a source.", sent: false },
    ];
    assert.deepEqual(saved.structuredContent.notes, expected);
    const model = await page.evaluate(() => window.modelContexts.at(-1));
    assert.equal(model.structuredContent, undefined);
    assert.deepEqual(JSON.parse(model.content[0].text.split("\n")[1]).notes, expected);
    assert.equal(await page.evaluate(() => window.calls.some(call => call.method === "ui/message")), false);

    await page.evaluate(() => { window.decline = true; });
    await app.getByRole("button", { name: "Done" }).tap();
    await app.locator("#inline-status").getByText("Not sent. Your notes are still here.").waitFor();
    assert.deepEqual(await page.evaluate(() => window.contexts.at(-1).structuredContent.notes), expected);
    assert.equal(await page.evaluate(() => window.calls.filter(call => call.method === "ui/message").length), 1);

    await launch.tap();
    await app.getByRole("button", { name: "Done" }).waitFor();
    await page.evaluate(() => { window.decline = false; window.changeMode("inline"); });
    await launch.waitFor();
    assert.equal(await page.evaluate(() => window.calls.filter(call => call.method === "ui/message").length), 1);
    await launch.tap();
    await app.getByRole("button", { name: "Done" }).tap();
    await waitForContext(page, state => state.notes.length === 2 && state.notes.every(note => note.sent));
    const [text] = await page.evaluate(() => window.accepted);
    assert.ok(text.startsWith("[mock-up feedback · Form v2]\n{"));
    const sent = JSON.parse(text.split("\n").at(-1));
    assert.deepEqual(sent.notes, expected.map(({ sent, ...note }) => note));
    assert.equal(await page.evaluate(() => window.calls.filter(call => call.method === "ui/message").length), 2);
  });
});

test("recreated documents recover the same version where storage is available", async () => {
  // why: a document reload must preserve the draft, while a new version starts with its own state.
  // catches: using document state only, or triggering a confirmation during resource teardown.
  await withHost(async (page, app, preview) => {
    await page.evaluate(() => window.mount("inline", false));
    await app.getByRole("button", { name: "Open Form v2 ⤢" }).tap();
    await app.getByRole("button", { name: "Feedback" }).tap();
    await leaveNote(app, preview.getByRole("button", { name: "Answer sheet" }), "Use a plural title.");
    await waitForContext(page, state => state.notes.length === 1);
    await page.evaluate(() => window.teardown());
    await page.waitForFunction(() => window.calls.some(call => call.id === "teardown" && call.result));
    assert.equal(await page.evaluate(() => window.calls.some(call => call.method === "ui/message")), false);

    await page.evaluate(() => {
      window.inlineOnConfirm = false;
      window.mount("fullscreen", false);
    });
    await preview.getByLabel("Feedback note 1").waitFor();
    await app.getByRole("button", { name: "Done" }).tap();
    await waitForContext(page, state => state.notes.length === 1 && state.notes[0].sent);
    await app.getByRole("button", { name: "Open Form v2 ⤢" }).waitFor();
    assert.equal(await page.evaluate(() => window.accepted.length), 1);
    assert.equal(await page.evaluate(() => window.calls.filter(call =>
      call.method === "ui/request-display-mode" && call.params.mode === "inline").length), 1);

    await page.evaluate(() => window.mount("fullscreen", false, "v3"));
    await app.getByRole("button", { name: "Feedback" }).tap();
    await leaveNote(app, preview.getByRole("button", { name: "Answer sheet" }), "Keep this layout.");
    await waitForContext(page, state => state.version === "v3" && state.notes.length === 1);
    const versionThree = await page.evaluate(() => window.contexts.at(-1).structuredContent.notes[0]);
    assert.equal(versionThree.text, "Keep this layout.");
    assert.equal(versionThree.number, 1);
  });
});

test("a note on a named diagram part reports its name and the shape it names", async () => {
  // why: the owner picks diagram parts for feedback; a bare <text> path cannot say which box was meant.
  // catches: reporting the tapped text node instead of the data-name, or highlighting the label, not its shape.
  await withHost(async (page, app, preview) => {
    await page.evaluate(() => window.mount());
    await app.getByRole("button", { name: "Open Form v2 ⤢" }).tap();
    await app.getByRole("button", { name: "Feedback" }).tap();
    await leaveNote(app, preview.getByText("Build slice"), "Wider box.");
    await waitForContext(page, state => state.notes.length === 1);
    const [note] = await page.evaluate(() => window.contexts.at(-1).structuredContent.notes);
    assert.equal(note.elementPath, "#d1-build");
    assert.equal(note.snippet, "D1 · card · Build slice");
  });
});

// Existing scenarios cover the "on" behavior; the halfway-mode tests pick their own mode.
async function mountTelemetry(page, app, markup, opaque = true, halfway = "on") {
  await page.evaluate(({ html, opaque, halfway }) => {
    window.inlineOnConfirm = false;
    window.mount("fullscreen", opaque, "v2", html, halfway);
  }, { html: "<!doctype html>" + markup, opaque, halfway });
  await app.locator("#toggle:enabled").waitFor();
}

test("control changes save with feedback hidden while timers and earlier replies are pending", async () => {
  // why: selection saves must survive a reviewer leaving immediately after changing a control.
  // catches: waiting for a timer or an earlier acknowledgement, or leaving the host with a stale snapshot.
  await withHost(async (page, app, preview) => {
    await mountTelemetry(page, app,
       '<input id="check" type="checkbox"><select data-name="Choice"><option>A</option><option>B</option></select>' +
      '<input id="text"><button id="note-target">Target</button>');
    await app.locator("html").evaluate(() => {
      window.setTimeout = () => 0;
    });
    await page.evaluate(() => { window.holdContextReplies = true; });
    await preview.locator("#check").check();
    await waitForContext(page, state => state.items?.["#check"]?.checked === true);
    const writes = await page.evaluate(() => window.contexts.length);
    await preview.locator("select").selectOption("B");
    await waitForContext(page, state => state.items?.Choice?.value === "B");
    const saved = await page.evaluate(() => window.contexts.at(-1).structuredContent);
    assert.ok(saved.page.documentHeight >= saved.page.viewportHeight);
    assert.deepEqual([saved.page.path, saved.page.title, saved.page.version], [path, "Form", "v2"]);
    assert.equal(saved.items.Choice.hasNote, false);
    assert.ok(Number.isFinite(saved.items.Choice.changedAt));
    assert.ok(await page.evaluate(() => window.contexts.length) > writes);
    await page.evaluate(() => {
      const contextWrites = window.calls.filter(call => call.method === "tools/call" && call.params.name === "save_mockup_state");
      window.holdContextReplies = false;
      window.releaseContext(contextWrites.at(-1).id);
      window.releaseContext(contextWrites.at(-2).id);
    });
    await page.waitForFunction(() => window.durableContext?.structuredContent.items.Choice?.value === "B");
    await preview.locator("#text").fill("Text change");
    await waitForContext(page, state => state.items["#text"]?.value === "Text change");
    await app.getByRole("button", { name: "Feedback" }).tap();
    await preview.locator("#note-target").tap();
    await waitForContext(page, state => state.selection?.elementPath === "#note-target");
    await app.locator("#note").fill("Immediate note");
    await app.getByRole("button", { name: "Add note" }).tap();
    await waitForContext(page, state => state.notes[0]?.text === "Immediate note");
  });
});

async function scrollFraction(preview, fraction) {
  await preview.locator("body").evaluate((_, fraction) => {
    const root = document.scrollingElement;
    scrollTo(0, Math.round((root.scrollHeight - root.clientHeight) * fraction));
  }, fraction);
}

const longPage = '<button id="target">Target</button><input id="c" type="checkbox"><div style="height:6000px"></div>';
const shortPage = '<button id="target">Target</button><input id="c" type="checkbox"><div style="height:1800px"></div>';
const fitPage = ["A", "B", "C", "D"].map(name => '<button data-name="' + name + '">' + name + '</button>').join("");

// Scrolling alone saves nothing in the sandbox, so a control change afterwards proves the saved max.
async function scrollThrough(page, preview) {
  for (const fraction of [0.51, 1, 0]) {
    await scrollFraction(preview, fraction);
    await page.waitForTimeout(250);
  }
  await preview.locator("#c").tap();
  await waitForContext(page, state => state.items?.["#c"]?.checked && state.scroll.max >= 0.99);
}

test("auto sends the halfway notice once on a page at least four viewports tall", async () => {
  // why: long reviews still get an early batch.
  // catches: a threshold that never fires or fires on every scroll.
  await withHost(async (page, app, preview) => {
    await mountTelemetry(page, app, longPage, true, "auto");
    await scrollThrough(page, preview);
    await page.waitForFunction(() => window.accepted.length === 1);
    assert.match(await page.evaluate(() => window.accepted[0]), /halfway/i);
    await scrollFraction(preview, 1);
    await scrollFraction(preview, 0.6);
    await new Promise(resolve => setTimeout(resolve, 1_200));
    assert.equal(await page.evaluate(() => window.accepted.length), 1);
  });
});

test("auto sends nothing on a scrollable page under four viewports", async () => {
  // why: a short page needs no progress check-in.
  // catches: treating half scroll as enough regardless of page height.
  await withHost(async (page, app, preview) => {
    await mountTelemetry(page, app, shortPage, true, "auto");
    await scrollThrough(page, preview);
    const saved = await page.evaluate(() => window.contexts.at(-1).structuredContent.page);
    assert.ok(saved.documentHeight < 4 * saved.viewportHeight && saved.documentHeight > saved.viewportHeight, JSON.stringify(saved));
    assert.equal(await page.evaluate(() => window.accepted.length), 0);
  });
});

test("auto sends nothing on a page that fits even after half the items are touched", async () => {
  // why: the touched-items signal belongs to "on" only.
  // catches: auto keeping the short-page item count.
  await withHost(async (page, app, preview) => {
    await mountTelemetry(page, app, fitPage, true, "auto");
    for (const name of ["A", "B", "C"]) await preview.locator('[data-name="' + name + '"]').tap();
    await waitForContext(page, state => state.items?.C);
    assert.equal(await page.evaluate(() => window.accepted.length), 0);
  });
});

test("off never sends the halfway notice but Done still sends feedback", async () => {
  // why: agents turn the check-in off for pages they expect to iterate on.
  // catches: off suppressing Done or still sending at half scroll or half the items.
  await withHost(async (page, app, preview) => {
    await mountTelemetry(page, app, longPage, true, "off");
    await app.getByRole("button", { name: "Feedback" }).tap();
    await leaveNote(app, preview.locator("#target"), "Kept for Done.");
    await scrollThrough(page, preview);
    assert.equal(await page.evaluate(() => window.accepted.length), 0);
    await app.getByRole("button", { name: "Done" }).tap();
    await page.waitForFunction(() => window.accepted.length === 1);
    assert.match(await page.evaluate(() => window.accepted[0]), /Kept for Done\./);
  });
});

test("an unknown halfway value behaves as auto", async () => {
  // why: a bad agent argument must not crash or force the notice on.
  // catches: treating any truthy value as on.
  await withHost(async (page, app, preview) => {
    await mountTelemetry(page, app, shortPage, true, "sometimes");
    await scrollThrough(page, preview);
    assert.equal(await page.evaluate(() => window.accepted.length), 0);
  });
});

test("scrolling past halfway sends once and Done sends only later feedback", async () => {
  // why: the agent can start with the first batch and gets only new work at Done.
  // catches: sending early, sending every time halfway is crossed, or repeating acknowledged notes.
  await withHost(async (page, app, preview) => {
    await mountTelemetry(page, app, '<button id="target">Target</button><input id="unchanged" data-name="Unchanged" type="checkbox"><div style="height:2200px"></div>');
    await preview.locator("#unchanged").check();
    await waitForContext(page, state => state.items.Unchanged?.checked);
    assert.equal(await page.evaluate(() => window.accepted.length), 0);
    await app.getByRole("button", { name: "Feedback" }).tap();
    await leaveNote(app, preview.locator("#target"), "First note.");
    assert.equal(await page.evaluate(() => window.accepted.length), 0);
    await scrollFraction(preview, 0.49);
    await waitForContext(page, state => state.scroll?.current > 0.48);
    assert.equal(await page.evaluate(() => window.accepted.length), 0);
    await scrollFraction(preview, 0.51);
    await page.waitForFunction(() => window.accepted.length === 1);
    await waitForContext(page, state => state.notes[0]?.sent);
    const [first] = await page.evaluate(() => window.accepted);
    assert.match(first, /halfway/i);
    assert.match(first, /First note\./);
    assert.equal(JSON.parse(first.split("\n").at(-1)).stateFile, path.replace(/\.html$/, ".state.json"));
    await preview.locator("body").evaluate(() => scrollTo(0, 0));
    await waitForContext(page, state => state.scroll?.current === 0 && state.scroll.max >= 0.5);
    await preview.locator("body").evaluate(() => scrollTo(0, 1600));
    await waitForContext(page, state => state.scroll?.current > 0.5);
    assert.equal(await page.evaluate(() => window.accepted.length), 1);
    await leaveNote(app, preview.locator("#target"), "Later note.");
    await app.getByRole("button", { name: "Done" }).tap();
    await page.waitForFunction(() => window.accepted.length === 2);
    const last = await page.evaluate(() => window.accepted.at(-1));
    assert.match(last, /Later note\./);
    assert.doesNotMatch(last, /First note\./);
    assert.equal(JSON.parse(last.split("\n").at(-1)).items, undefined);
  });
});

test("a non-scrolling page sends only when half its named items have been touched", async () => {
  // why: short mock-ups need a progress signal even when their scroll fraction is zero.
  // catches: counting repeated touches or an unnamed item toward the threshold.
  await withHost(async (page, app, preview) => {
    await mountTelemetry(page, app,
      '<span>Unnamed</span>' + ["A", "B", "C", "D"].map(name =>
        '<button data-name="' + name + '">' + name + '</button>').join(""));
    await preview.getByText("Unnamed", { exact: true }).tap();
    await preview.locator('[data-name="A"]').tap();
    await preview.locator('[data-name="A"]').tap();
    await waitForContext(page, state => state.items?.A);
    assert.equal(await page.evaluate(() => window.accepted.length), 0);
    await preview.locator('[data-name="B"]').tap();
    await page.waitForFunction(() => window.accepted.length === 1);
    const [message] = await page.evaluate(() => window.accepted);
    assert.match(message, /halfway/i);
    const delivered = JSON.parse(message.split("\n").at(-1));
    assert.equal(delivered.items, undefined);
    assert.equal(delivered.stateFile, path.replace(/\.html$/, ".state.json"));
    const items = await page.evaluate(() => window.savedStates.v2.items);
    assert.equal(items.A.named, true);
    assert.equal(items.B.named, true);
  });
});

test("large item state stays durable while model context excludes click logs", async () => {
  // why: the host enforces a byte limit on the combined context payload.
  // catches: counting characters, dropping notes, or keeping older items ahead of recent touches.
  await withHost(async (page, app, preview) => {
    await mountTelemetry(page, app, '<button id="target">Target</button>' +
      Array.from({ length: 30 }, (_, index) => '<input id="item-' + index + '">').join(""));
    await app.getByRole("button", { name: "Feedback" }).tap();
    await leaveNote(app, preview.locator("#target"), "Keep this note.");
    await waitForContext(page, state => state.items["#target"]?.hasNote === true);
    await app.getByRole("button", { name: "Hide notes" }).tap();
    await preview.locator("input").evaluateAll(inputs => {
      for (const input of inputs) {
        input.value = "🌲".repeat(250);
        input.dispatchEvent(new Event("change", { bubbles: true }));
      }
    });
    await waitForContext(page, state => state.items?.["#item-29"]);
    const contexts = await page.evaluate(() => window.contexts);
    const models = await page.evaluate(() => window.modelContexts);
    for (const model of models) {
      assert.equal(model.structuredContent, undefined);
      assert.ok(Buffer.byteLength(model.content[0].text) < 2000);
      assert.ok(!model.content[0].text.includes("🌲"));
    }
    const latest = contexts.at(-1).structuredContent;
    assert.equal(latest.notes[0].text, "Keep this note.");
    assert.equal(latest.notes[0].elementPath, "#target");
    assert.equal(latest.items["#item-0"].value, "🌲".repeat(250));
    assert.equal(latest.items["#item-29"].value, "🌲".repeat(250));
  });
});

test("radio changes update touched peers and details report their actual open state", async () => {
  // why: a change can affect another control and nested disclosures need their authored initial state.
  // catches: keeping an unchecked radio marked checked or stripping an interactive summary.
  await withHost(async (page, app, preview) => {
    await mountTelemetry(page, app,
      '<input id="first" data-name="First" name="choice" type="radio"><input id="second" data-name="Second" name="choice" type="radio">' +
      '<details id="details"><summary>More</summary>Details</details><details id="default-summary">Body</details><div style="height:2200px"></div>');
    await preview.locator("#first").check();
    await waitForContext(page, state => state.items?.First?.checked === true);
    const count = await page.evaluate(() => window.contexts.length);
    await preview.locator("#second").check();
    await waitForContext(page, state => state.items?.Second?.checked === true &&
      state.items.First?.checked === false);
    assert.equal(await page.evaluate(() => window.contexts.length), count + 1);
    const before = await page.evaluate(() => window.contexts.at(-1).structuredContent);
    assert.equal(before.items["#details"], undefined);
    assert.equal(await preview.locator("#details").evaluate(element => element.open), false);
    await preview.getByText("More", { exact: true }).tap();
    await waitForContext(page, state => state.items["#details"]?.open === true);
    await preview.getByText("More", { exact: true }).tap();
    await waitForContext(page, state => state.items["#details"]?.open === false);
    await preview.locator("#default-summary").click({ position: { x: 5, y: 5 } });
    await waitForContext(page, state => state.items["#default-summary"]?.open === true);
  });
});

test("a declined halfway confirmation stays once per saved version and Done can send the notes", async () => {
  // why: T3 takes the app inline to ask for approval, and a decline must leave notes available.
  // catches: retrying halfway after a same-version remount or marking a declined note sent.
  await withHost(async (page, app, preview) => {
    await page.evaluate(() => {
      window.decline = true;
      window.mount("fullscreen", false, "v2",
        '<!doctype html><button id="target">Target</button><div style="height:2200px"></div>', "on");
    });
    await app.getByRole("button", { name: "Feedback" }).tap();
    await leaveNote(app, preview.locator("#target"), "Awaiting approval.");
    await preview.locator("body").evaluate(() => scrollTo(0, 1600));
    await app.locator("#inline-status").getByText("Halfway notice was not sent.", { exact: false }).waitFor();
    const declined = await page.evaluate(() => window.contexts.at(-1).structuredContent);
    assert.equal(declined.notes[0].sent, false);
    assert.equal(await page.evaluate(() => window.accepted.length), 0);
    await page.evaluate(() => {
      window.decline = false;
      window.mount("fullscreen", false);
    });
    await app.locator("#toggle:enabled").waitFor();
    await preview.locator("body").evaluate(() => scrollTo(0, 1500));
    await waitForContext(page, state => state.scroll?.current >= 0.5 && state.notes.length === 1);
    assert.equal(await page.evaluate(() => window.calls.filter(call => call.method === "ui/message").length), 1);
    await app.getByRole("button", { name: "Done" }).tap();
    await page.waitForFunction(() => window.accepted.length === 1);
    assert.match(await page.evaluate(() => window.accepted[0]), /Awaiting approval\./);
    await page.evaluate(() => window.mount("fullscreen", false, "v3"));
    await app.locator("#toggle:enabled").waitFor();
    await scrollFraction(preview, 0.6);
    await page.waitForFunction(() => window.accepted.length === 2);
    assert.match(await page.evaluate(() => window.accepted[1]), /v3.*Halfway notice/);
  });
});

test("scroll saves are throttled and back flushes the latest position silently", async () => {
  // why: scroll updates can wait briefly, but leaving the preview must preserve the last position.
  // catches: writing every scroll event, dropping the pending write, or asking to send when going back.
  await withHost(async (page, app, preview) => {
    await mountTelemetry(page, app, '<div style="height:2200px"></div>', false);
    await app.locator("html").evaluate(() => {
      const now = performance.now();
      Object.defineProperty(performance, "now", { value: () => now });
      const schedule = window.setTimeout.bind(window);
      window.setTimeout = (callback, delay) => delay <= 1000 ? 0 : schedule(callback, delay);
      window.addEventListener("message", event => {
        if (event.data?.type === "mockup-kit/geometry") window.lastFraction = event.data.current;
      });
    });
    await preview.locator("body").evaluate(() => scrollTo(0, 200));
    await waitForContext(page, state => state.scroll?.current > 0);
    const count = await page.evaluate(() => window.contexts.length);
    const first = await app.locator("html").evaluate(() => window.lastFraction);
    await preview.locator("body").evaluate(() => scrollTo(0, 1100));
    const frame = await (await page.locator("#app").elementHandle()).contentFrame();
    await frame.waitForFunction(fraction => window.lastFraction > fraction, first);
    const latest = await app.locator("html").evaluate(() => window.lastFraction);
    assert.equal(await page.evaluate(() => window.contexts.length), count);
    await page.evaluate(() => window.changeMode("inline"));
    await page.waitForFunction(fraction =>
      window.contexts.at(-1).structuredContent.scroll.current === fraction, Math.floor(latest * 10_000) / 10_000);
    assert.equal(await page.evaluate(() => window.contexts.length), count + 1);
    assert.equal(await page.evaluate(() => window.accepted.length), 0);
  });
});

test("a hidden-overflow page waits for the selected note before asking halfway", async () => {
  await withHost(async (page, app, preview) => {
    await mountTelemetry(page, app,
      '<style>html,body{overflow:hidden}</style><button data-name="A">A</button>' +
      '<button data-name="B">B</button><div style="height:2200px"></div>');
    await app.getByRole("button", { name: "Feedback" }).tap();
    await preview.locator('[data-name="A"]').tap();
    await app.locator("#note").fill("Include this note.");
    assert.equal(await page.evaluate(() => window.accepted.length), 0);
    await app.getByRole("button", { name: "Add note" }).tap();
    await page.waitForFunction(() => window.accepted.length === 1);
    assert.match(await page.evaluate(() => window.accepted[0]), /Include this note/);
  });
});

test("an opaque remount restores prior feedback during passive scrolling", async () => {
  await withHost(async (page, app, preview) => {
    const html = '<button id="target">Target</button><div style="height:2200px"></div>';
    await mountTelemetry(page, app, html);
    await app.getByRole("button", { name: "Feedback" }).tap();
    await leaveNote(app, preview.locator("#target"), "Keep prior feedback.");
    await waitForContext(page, state => state.notes[0]?.text === "Keep prior feedback.");
    const count = await page.evaluate(() => window.contexts.length);
    await mountTelemetry(page, app, html);
    await preview.locator("body").evaluate(() => scrollTo(0, 200));
    await page.evaluate(() => window.teardown());
    await page.waitForFunction(() => window.calls.some(call => call.id === "teardown" && call.result));
    assert.ok(await page.evaluate(() => window.contexts.length) > count);
    assert.equal(await page.evaluate(() => window.durableContext.structuredContent.notes[0]?.text), "Keep prior feedback.");

  });
});

test("a draft write during a pending scroll save still triggers halfway", async () => {
  await withHost(async (page, app, preview) => {
    await mountTelemetry(page, app, '<button id="draft-target">Draft target</button><div style="height:2200px"></div>');
    await app.getByRole("button", { name: "Feedback" }).tap();
    await preview.locator("#draft-target").tap();
    await waitForContext(page, state => state.selection?.elementPath === "#draft-target");
    await app.locator("html").evaluate(() => {
      const schedule = window.setTimeout.bind(window);
      window.setTimeout = (callback, delay) => delay <= 1000 ? 0 : schedule(callback, delay);
      const now = performance.now();
      Object.defineProperty(performance, "now", { value: () => now });
      window.addEventListener("message", event => {
        if (event.data?.type === "mockup-kit/geometry") window.lastFraction = event.data.current;
      });
    });
    await scrollFraction(preview, 0.2);
    await waitForContext(page, state => state.scroll?.current > 0.19);
    await scrollFraction(preview, 0.6);
    const frame = await (await page.locator("#app").elementHandle()).contentFrame();
    await frame.waitForFunction(() => window.lastFraction >= 0.59);
    await app.locator("#note").fill("Draft still in progress.");
    await page.waitForFunction(() => window.accepted.length === 1);
    await waitForContext(page, state => state.draft === "Draft still in progress." && state.halfwayRequested);
  });
});


test("delivered notes shrink to a pointer and tuning state reloads in an opaque remount", async () => {
  // why: repeated compaction must not replay delivered feedback or named tuning blobs.
  await withHost(async (page, app, preview) => {
    const html = '<button id="target">Target</button><select data-name="fit-state"><option>A</option><option>B</option></select>';
    await mountTelemetry(page, app, html);
    await preview.locator("select").selectOption("B");
    await app.getByRole("button", { name: "Feedback" }).tap();
    await leaveNote(app, preview.locator("#target"), "A note to deliver.");
    await app.getByRole("button", { name: "Done", exact: true }).tap();
    await page.waitForFunction(() => window.contexts.at(-1).structuredContent.notes[0]?.sent);
    await page.waitForFunction(() => window.modelContexts.at(-1)?.content[0].text.includes("1 notes") &&
      !window.modelContexts.at(-1).content[0].text.includes("A note to deliver."));
    const model = await page.evaluate(() => window.modelContexts.at(-1));
    assert.ok(Buffer.byteLength(model.content[0].text) <= 300);
    assert.equal(model.structuredContent, undefined);
    assert.match(model.content[0].text, /form\.state\.json/);
    await mountTelemetry(page, app, html);
    await app.getByRole("button", { name: "Feedback" }).tap();
    await preview.locator("#target").tap();
    await waitForContext(page, state => state.notes[0]?.sent && state.items["fit-state"]?.value === "B");
  });
});


test("a failed state save keeps feedback unsent and newer local notes survive remount", async () => {
  // why: a state-file pointer must never replace feedback whose file failed to save.
  await withHost(async (page, app, preview) => {
    const html = '<button id="target">Target</button>';
    await mountTelemetry(page, app, html, false);
    await app.getByRole("button", { name: "Feedback" }).tap();
    await leaveNote(app, preview.locator("#target"), "Saved note.");
    await waitForContext(page, state => state.notes.length === 1);
    await page.evaluate(() => { window.failState = true; });
    await leaveNote(app, preview.locator("#target"), "Newer local note.");
    await app.getByRole("button", { name: "Done", exact: true }).tap();
    await app.locator("#feedback-status").getByText("Not sent. Save feedback before sending.", { exact: false }).waitFor();
    assert.equal(await page.evaluate(() => window.accepted.length), 0);
    await page.evaluate(() => { window.failState = false; });
    await mountTelemetry(page, app, html, false);
    await app.getByRole("button", { name: "Feedback" }).tap();
    await preview.locator("#target").tap();
    await waitForContext(page, state => state.notes.length === 2);
    const notes = await page.evaluate(() => window.savedStates.v2.notes);
    assert.deepEqual(notes.map(note => note.text), ["Saved note.", "Newer local note."]);
    assert.ok(notes.every(note => !note.sent));
  });
});
