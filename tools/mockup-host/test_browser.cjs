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
const path = "/home/mini/Documents/repos/demo.research/form.html";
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
  window.accepted = [];
  window.decline = false;
  window.inlineOnConfirm = true;
  window.holdContextReplies = false;

  function post(payload) {
    frame.contentWindow.postMessage({ jsonrpc: "2.0", ...payload }, "*");
  }

  window.mount = (displayMode = "inline", opaque = true, version = args.version, html = markup) => {
    markup = html;
    mode = displayMode;
    args = { ...args, version };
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
        post({ id, result: { structuredContent: { html: markup } } });
        break;
      case "ui/request-display-mode":
        window.changeMode(params.mode);
        post({ id, result: { mode } });
        break;
      case "ui/update-model-context":
        window.contexts.push(params);
        if (window.holdContextReplies) break;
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
  browser = await chromium.launch();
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
    assert.equal(await page.evaluate(() => window.calls.some(call => call.method === "tools/call")), false);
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
    assert.deepEqual(JSON.parse(saved.content[0].text.split("\n")[1]), saved.structuredContent);
    assert.equal(await page.evaluate(() => window.calls.some(call => call.method === "ui/message")), false);

    await page.evaluate(() => { window.decline = true; });
    await app.getByRole("button", { name: "Done" }).tap();
    await app.locator("#inline-status").getByText("Not sent. Your notes are still here.").waitFor();
    assert.deepEqual(await page.evaluate(() => window.contexts.at(-1).structuredContent.notes), expected);
    assert.equal(await page.evaluate(() => window.calls.filter(call => call.method === "ui/message").length), 1);

    await launch.tap();
    await app.getByRole("button", { name: "Done" }).waitFor();
    await page.evaluate(() => { window.decline = false; window.changeMode("inline"); });
    await waitForContext(page, state => state.notes.length === 2 && state.notes.every(note => note.sent));
    const text = "[mock-up feedback · Form v2]\n1. Answer sheet — Make the title shorter.\n" +
      "2. Second answer — This answer needs a source.\n\n" + JSON.stringify({ path, version: "v2", notes: expected.map(({ sent, ...note }) => note) });
    assert.deepEqual(await page.evaluate(() => window.accepted), [text]);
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

async function mountTelemetry(page, app, markup) {
  await page.evaluate(html => {
    window.inlineOnConfirm = false;
    window.mount("fullscreen", true, "v2", html);
  }, "<!doctype html>" + markup);
  await app.getByRole("button", { name: "Feedback" }).waitFor();
  await app.locator("#toggle").evaluate(button => {
    if (button.disabled) return new Promise(resolve => {
      const observer = new MutationObserver(() => {
        if (!button.disabled) {
          observer.disconnect();
          resolve();
        }
      });
      observer.observe(button, { attributes: true, attributeFilter: ["disabled"] });
    });
  });
}

test("control changes save with feedback hidden while timers and earlier replies are pending", async () => {
  // why: selection saves must survive a reviewer leaving immediately after changing a control.
  // catches: a debounce or a pending host acknowledgement blocking the next context write.
  await withHost(async (page, app, preview) => {
    await mountTelemetry(page, app,
      '<input id="check" type="checkbox"><select data-name="Choice"><option>A</option><option>B</option></select>');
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
  });
});

test("scrolling past halfway sends once and Done sends only later feedback", async () => {
  // why: the agent can start with the first batch and gets only new work at Done.
  // catches: sending early, sending every time halfway is crossed, or repeating acknowledged notes.
  await withHost(async (page, app, preview) => {
    await mountTelemetry(page, app, '<button id="target">Target</button><div style="height:2200px"></div>');
    await app.getByRole("button", { name: "Feedback" }).tap();
    await leaveNote(app, preview.locator("#target"), "First note.");
    assert.equal(await page.evaluate(() => window.accepted.length), 0);
    await preview.locator("body").evaluate(() => scrollTo(0, 1500));
    await page.waitForFunction(() => window.accepted.length === 1);
    await waitForContext(page, state => state.notes[0]?.sent);
    const [first] = await page.evaluate(() => window.accepted);
    assert.match(first, /halfway/i);
    assert.match(first, /First note\./);
    assert.equal(JSON.parse(first.split("\n").at(-1)).items["#target"].hasNote, true);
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
  });
});

test("a non-scrolling page sends only when half its named items have been touched", async () => {
  // why: short mock-ups need a progress signal even when their scroll fraction is zero.
  // catches: counting repeated touches or an unnamed item toward the threshold.
  await withHost(async (page, app, preview) => {
    await mountTelemetry(page, app,
      '<button>Unnamed</button>' + ["A", "B", "C", "D"].map(name =>
        '<button data-name="' + name + '">' + name + '</button>').join(""));
    await preview.getByRole("button", { name: "Unnamed" }).tap();
    await preview.locator('[data-name="A"]').tap();
    await preview.locator('[data-name="A"]').tap();
    await waitForContext(page, state => state.items?.A);
    assert.equal(await page.evaluate(() => window.accepted.length), 0);
    await preview.locator('[data-name="B"]').tap();
    await page.waitForFunction(() => window.accepted.length === 1);
    const [message] = await page.evaluate(() => window.accepted);
    assert.match(message, /halfway/i);
    assert.deepEqual(Object.keys(JSON.parse(message.split("\n").at(-1)).items), ["A", "B"]);
  });
});

test("oversized item state evicts older entries and preserves notes", async () => {
  // why: the host enforces a byte limit on the combined context payload.
  // catches: counting characters, dropping notes, or keeping older items ahead of recent touches.
  await withHost(async (page, app, preview) => {
    await mountTelemetry(page, app, '<button id="target">Target</button>' +
      Array.from({ length: 30 }, (_, index) => '<input id="item-' + index + '">').join(""));
    await app.getByRole("button", { name: "Feedback" }).tap();
    await leaveNote(app, preview.locator("#target"), "Keep this note.");
    await app.getByRole("button", { name: "Hide notes" }).tap();
    await preview.locator("input").evaluateAll(inputs => {
      for (const input of inputs) {
        input.value = "🌲".repeat(250);
        input.dispatchEvent(new Event("change", { bubbles: true }));
      }
    });
    await waitForContext(page, state => state.items?.["#item-29"]);
    const contexts = await page.evaluate(() => window.contexts);
    for (const { content, structuredContent } of contexts) {
      assert.ok(Buffer.byteLength(content[0].text + "\n" + JSON.stringify(structuredContent)) <= 16 * 1024);
    }
    const latest = contexts.at(-1).structuredContent;
    assert.equal(latest.notes[0].text, "Keep this note.");
    assert.equal(latest.items["#target"].hasNote, true);
    assert.equal(latest.items["#item-0"], undefined);
    assert.equal(latest.items["#item-29"].value, "🌲".repeat(250));
  });
});
