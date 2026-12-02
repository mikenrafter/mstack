"use strict";

(() => {
  const byId = id => document.getElementById(id);
  const launcher = byId("launcher");
  const preview = byId("mockup");
  const toggle = byId("toggle");
  const done = byId("exit");
  const editor = byId("editor");
  const note = byId("note");
  const add = byId("add");

  const requests = new Map();
  let nextRequest = 1;
  let context = {};
  let initialized = false;
  let state;
  let storageKey;
  let loaded = false;
  let frameReady = false;
  let editing = false;
  let sending = false;
  let actionStatus = "";
  let saveStatus = "";
  let queuedContext;
  let contextWriter;

  function post(message) {
    parent.postMessage({ jsonrpc: "2.0", ...message }, "*");
  }

  function request(method, params, timeout = 30_000) {
    return new Promise((resolve, reject) => {
      const id = nextRequest++;
      const timer = timeout && setTimeout(() => {
        requests.delete(id);
        reject(new Error("T3 did not reply."));
      }, timeout);
      requests.set(id, message => {
        clearTimeout(timer);
        if (message.error) reject(new Error(message.error.message));
        else resolve(message.result);
      });
      post({ id, method, params });
    });
  }

  function heading(feedback) {
    const label = [feedback.title, feedback.version].filter(Boolean).join(" ");
    return "[mock-up feedback · " + label + "]";
  }

  function snapshot(feedback) {
    return {
      content: [{ type: "text", text: heading(feedback) + "\n" + JSON.stringify(feedback) }],
      structuredContent: feedback,
    };
  }

  function fitsContext(feedback) {
    const { content, structuredContent } = snapshot(feedback);
    const combined = content[0].text + "\n" + JSON.stringify(structuredContent);
    return new TextEncoder().encode(combined).byteLength <= 16 * 1024;
  }

  function showStatus() {
    const status = [actionStatus, saveStatus].filter(Boolean).join(" ");
    byId("feedback-status").textContent = status;
    byId("inline-status").textContent = status;
    resize();
  }

  function persist() {
    try {
      localStorage.setItem(storageKey, JSON.stringify(state));
    } catch {
      // T3 can give this document an opaque origin.
    }
    queuedContext = snapshot(state);
    if (contextWriter) return contextWriter;
    contextWriter = (async () => {
      while (queuedContext) {
        const next = queuedContext;
        queuedContext = undefined;
        try {
          await request("ui/update-model-context", next, 5_000);
          saveStatus = "";
        } catch {
          saveStatus = "T3 could not autosave feedback.";
        }
        showStatus();
      }
      contextWriter = undefined;
    })();
    return contextWriter;
  }

  function change(next) {
    if (!fitsContext(next)) {
      actionStatus = "Feedback has reached T3’s storage limit.";
      showStatus();
      return false;
    }
    state = next;
    actionStatus = "";
    persist();
    renderFeedback();
    return true;
  }

  function isSelection(selection) {
    return typeof selection?.elementPath === "string" && selection.elementPath.length > 0 &&
      selection.elementPath.length <= 512 && typeof selection.snippet === "string" &&
      selection.snippet.length <= 80 && Number.isSafeInteger(selection.viewportWidth) &&
      selection.viewportWidth > 0;
  }

  function loadState(args) {
    const { path, title = "", version = "" } = args;
    state = {
      path,
      title: title.trim() || path.split("/").at(-1),
      version: version.trim(),
      notes: [],
      selection: null,
      draft: "",
    };
    storageKey = "mockup-kit:" + JSON.stringify([state.path, state.version]);
    try {
      const saved = JSON.parse(localStorage.getItem(storageKey));
      if (saved?.path === path && saved.version === state.version &&
          typeof saved.draft === "string" && Array.isArray(saved.notes) &&
          (saved.selection === null || isSelection(saved.selection))) {
        state = { ...saved, title: state.title };
      }
    } catch {
      // The default state also covers unavailable storage and invalid JSON.
    }
  }

  function showAnnotations() {
    if (!frameReady) return;
    preview.contentWindow.postMessage({
      type: "mockup-kit/annotations",
      enabled: editing && !sending,
      selected: editing ? state.selection?.elementPath : null,
      pins: state.notes.map(({ elementPath, number }) => ({ elementPath, number })),
    }, "*");
  }

  function renderFeedback() {
    toggle.textContent = editing ? "Hide notes" : "Feedback";
    toggle.setAttribute("aria-expanded", String(editing));
    toggle.disabled = !frameReady || sending;
    editor.hidden = !editing;
    done.disabled = sending;
    const selection = state?.selection;
    byId("target").textContent = selection?.snippet || "Tap an element to leave a note.";
    note.disabled = !selection || sending;
    add.disabled = !selection || !state.draft.trim() || sending;
    if (note.value !== (state?.draft ?? "")) note.value = state?.draft ?? "";
    showAnnotations();
    showStatus();
  }

  async function showMockup() {
    loaded = true;
    byId("load-status").textContent = "Loading mock-up…";
    try {
      const result = await request("tools/call", { name: "mockup_page", arguments: { path: state.path } });
      if (result?.isError || typeof result?.structuredContent?.html !== "string") {
        throw new Error(result?.content?.[0]?.text || "The server did not return HTML.");
      }
      const url = URL.createObjectURL(mockupDocument(result.structuredContent.html, context.styles?.variables, context.theme));
      preview.addEventListener("load", () => URL.revokeObjectURL(url), { once: true });
      preview.title = state.title;
      preview.src = url;
      preview.hidden = false;
      byId("load-status").textContent = "";
    } catch (error) {
      byId("load-status").textContent = "Could not load the mock-up. " + error.message;
      loaded = false;
    }
  }

  function render() {
    const full = context.displayMode === "fullscreen";
    byId("inline").hidden = full;
    byId("fullscreen").hidden = !full;
    if (state) {
      byId("launch-name").textContent = [state.title, state.version].filter(Boolean).join(" ");
      launcher.setAttribute("aria-label", ["Open", state.title, state.version, "⤢"].filter(Boolean).join(" "));
      launcher.hidden = false;
      if (full && !loaded) void showMockup();
    }
    renderFeedback();
  }

  function updateHost(changes) {
    const wasFullscreen = context.displayMode === "fullscreen";
    context = { ...context, ...changes };
    const root = document.documentElement;
    if (context.theme === "light" || context.theme === "dark") root.style.colorScheme = context.theme;
    for (const [name, value] of Object.entries(themeVariables(context.styles?.variables))) {
      if (name.startsWith("--") && typeof value === "string") root.style.setProperty(name, value);
    }
    if (wasFullscreen && context.displayMode !== "fullscreen" && !sending) {
      void finish(false);
    }
    render();
  }

  function addNote() {
    const text = state.draft.trim();
    if (!text || !state.selection) return true;
    return change({ ...state, draft: "", selection: null, notes: [...state.notes, {
      number: state.notes.length + 1,
      path: state.path,
      version: state.version,
      ...state.selection,
      text,
      sent: false,
    }] });
  }

  async function finish(exit) {
    if (sending) return;
    if (state && !addNote()) return;
    const unsent = state?.notes.filter(entry => !entry.sent) ?? [];
    editing = false;
    sending = true;
    renderFeedback();
    try {
      if (unsent.length) {
        await contextWriter;
        const list = unsent.map(entry => entry.number + ". " + entry.snippet + " — " + entry.text);
        const notes = unsent.map(({ sent, ...entry }) => entry);
        const json = JSON.stringify({ path: state.path, version: state.version, notes });
        const text = [heading(state), ...list, "", json].join("\n");
        try {
          const reply = await request("ui/message", { role: "user", content: [{ type: "text", text }] }, 0);
          if (reply?.isError) throw new Error("T3 did not send the message.");
        } catch {
          actionStatus = "Not sent. Your notes are still here.";
          return;
        }
        state = { ...state, notes: state.notes.map(entry => ({ ...entry, sent: true })) };
        await persist();
      }
      if (exit && context.displayMode === "fullscreen") {
        try {
          const result = await request("ui/request-display-mode", { mode: "inline" });
          updateHost({ displayMode: result.mode });
          if (result.mode !== "inline") throw new Error();
        } catch {
          actionStatus = "T3 could not exit full screen.";
        }
      }
    } finally {
      sending = false;
      renderFeedback();
    }
  }

  window.addEventListener("message", async event => {
    const message = event.data;
    if (event.source === preview.contentWindow && message?.type) {
      if (message.type === "mockup-kit/ready") {
        frameReady = true;
        renderFeedback();
      } else if (message.type === "mockup-kit/selected" && editing && !sending) {
        if (isSelection(message.selection)) {
          const { elementPath, snippet, viewportWidth } = message.selection;
          change({ ...state, selection: { elementPath, snippet, viewportWidth } });
        } else {
          actionStatus = "Choose a nearby element for this note.";
          showStatus();
        }
      }
      return;
    }
    if (event.source !== parent || message?.jsonrpc !== "2.0") return;

    if (message.id != null && !message.method) {
      const resolve = requests.get(message.id);
      requests.delete(message.id);
      resolve?.(message);
      return;
    }
    switch (message.method) {
      case "ui/notifications/tool-input":
        if (!state && typeof message.params?.arguments?.path === "string") {
          loadState(message.params.arguments);
          render();
        }
        break;
      case "ui/notifications/host-context-changed":
        updateHost(message.params);
        break;
      case "ui/resource-teardown":
        if (state && saveStatus) await persist();
        else if (contextWriter) await contextWriter;
        post({ id: message.id, result: {} });
        break;
    }
  });

  launcher.addEventListener("click", async () => {
    actionStatus = "";
    showStatus();
    try {
      const result = await request("ui/request-display-mode", { mode: "fullscreen" });
      updateHost({ displayMode: result.mode });
      if (result.mode !== "fullscreen") throw new Error();
    } catch {
      actionStatus = "Full screen is unavailable.";
      showStatus();
    }
  });
  toggle.addEventListener("click", () => {
    editing = !editing;
    renderFeedback();
  });
  editor.addEventListener("submit", event => {
    event.preventDefault();
    addNote();
  });
  note.addEventListener("input", () => {
    if (!change({ ...state, draft: note.value })) note.value = state.draft;
  });
  done.addEventListener("click", () => void finish(true));

  let lastHeight = 0;
  function resize() {
    if (!initialized || context.displayMode === "fullscreen") return;
    const height = Math.ceil(byId("inline").getBoundingClientRect().height);
    if (height > 0 && height !== lastHeight) {
      lastHeight = height;
      post({ method: "ui/notifications/size-changed", params: { height } });
    }
  }

  new ResizeObserver(resize).observe(byId("inline"));
  request("ui/initialize", {
    protocolVersion: "2026-01-26",
    appInfo: { name: "mockup-host", version: "1.0.0" },
    appCapabilities: { availableDisplayModes: ["inline", "fullscreen"] },
  }).then(result => {
    initialized = true;
    updateHost(result.hostContext);
    post({ method: "ui/notifications/initialized", params: {} });
  }).catch(() => {
    actionStatus = "T3’s mock-up host is unavailable.";
    showStatus();
  });
})();
