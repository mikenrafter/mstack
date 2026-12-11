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
  const encoder = new TextEncoder();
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
  const contextWrites = new Set();
  const touchedNames = new Set();
  let latestWrite = 0;
  let newestAcknowledged = 0;
  let needsContextRewrite = false;
  let namedItems = [];
  let scrollDirty = false;
  let scrollTimer;
  let lastScrollWrite = -Infinity;
  let scrollable = false;
  let observedMax = 0;
  let halfwayMode = "auto";
  let newestItemChange = 0;
  let assistantStatus;
  let statusTimer;
  let checkingStatus = false;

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

  function statePath(feedback) {
    return feedback.path.replace(/\.html$/, ".state.json");
  }

  function snapshot(feedback) {
    const notes = feedback.notes.filter(entry => !entry.sent);
    const pointer = heading(feedback) + " " + feedback.path + " · " + feedback.notes.length +
      " notes · state: " + statePath(feedback);
    const pending = [];
    for (const entry of notes) {
      if (encoder.encode(JSON.stringify([...pending, entry])).byteLength > 6000) break;
      pending.push(entry);
    }
    const remainder = notes.length - pending.length;
    const details = pending.length ? "\n" + JSON.stringify({
      feedbackThrough: feedback.feedbackMarks.at(-1) ?? 0, notes: pending,
    }) : "";
    return { content: [{ type: "text", text: pointer + details +
      (remainder ? "\n" + remainder + " more unsent notes in the state file." : "") }] };
  }

  function fitsContext(feedback) {
    return encoder.encode(JSON.stringify(feedback)).byteLength <= 5 * 1024 * 1024;
  }

  function showStatus() {
    const status = [actionStatus, saveStatus].filter(Boolean).join(" ");
    byId("feedback-status").textContent = status;
    byId("inline-status").textContent = status;
    resize();
  }

  function renderAssistantStatus() {
    const notice = byId("assistant-status");
    const text = assistantStatus?.text ?? "";
    if (notice.textContent !== text) notice.textContent = text;
    notice.hidden = !text;
    notice.classList.toggle("stale", Boolean(text &&
      state.feedbackMarks.filter(mark => mark > assistantStatus.feedbackThrough).length >= 2));
  }

  function reviewVisible() {
    return state && context.displayMode === "fullscreen" && !document.hidden;
  }

  async function refreshAssistantStatus() {
    if (!reviewVisible() || checkingStatus) return;
    checkingStatus = true;
    try {
      const { path, version } = state;
      const result = await request("tools/call", { name: "mockup_status", arguments: { path, version } }, 5_000);
      if (!result?.isError && result?.structuredContent && "status" in result.structuredContent) {
        assistantStatus = result.structuredContent.status;
        renderAssistantStatus();
      }
    } catch {
      // A status lookup cannot interrupt feedback or autosave.
    } finally {
      checkingStatus = false;
    }
  }

  function syncStatusPolling() {
    if (reviewVisible() && statusTimer === undefined) {
      void refreshAssistantStatus();
      statusTimer = setInterval(refreshAssistantStatus, 3_000);
    } else if (!reviewVisible() && statusTimer !== undefined) {
      clearInterval(statusTimer);
      statusTimer = undefined;
    }
  }

  function markFeedback(next) {
    const mark = Math.max(Math.ceil(itemChangeTime()), (next.feedbackMarks.at(-1) ?? 0) + 1);
    return { ...next, feedbackMarks: [...next.feedbackMarks.slice(-1), mark] };
  }

  function persist(bounded = fitItems(state)) {
    if (!bounded) return;
    state = { ...bounded, savedAt: itemChangeTime() };
    if (!latestWrite && state.recreated && !state.notes.length && !state.selection &&
        !Object.keys(state.items).length) {
      scrollDirty = false;
      return;
    }
    scrollDirty = false;
    try {
      localStorage.setItem(storageKey, JSON.stringify(state));
    } catch {
      // T3 can give this document an opaque origin.
    }
    if (state.recreated) {
      const { recreated, ...feedback } = state;
      state = feedback;
    }
    writeContext(state);
  }

  function writeContext(feedback = state) {
    const sequence = ++latestWrite;
    const modelSnapshot = snapshot(feedback);
    const write = request("tools/call", { name: "save_mockup_state", arguments: {
      path: feedback.path, version: feedback.version, state: feedback,
    } }, 5_000).then(result => {
      if (result?.isError) throw new Error("State save failed.");
      return request("ui/update-model-context", modelSnapshot, 5_000);
    })
      .then(() => settle(""), () => settle("T3 could not autosave feedback."))
      .finally(() => {
        contextWrites.delete(write);
        if (contextWrites.size === 0 && needsContextRewrite) {
          needsContextRewrite = false;
          writeContext();
        }
      });
    contextWrites.add(write);

    function settle(status) {
      if (!status) {
        needsContextRewrite = sequence < newestAcknowledged;
        newestAcknowledged = Math.max(newestAcknowledged, sequence);
      }
      if (sequence === latestWrite) {
        saveStatus = status;
        showStatus();
      }
    }
  }

  async function waitForSaves() {
    while (contextWrites.size) await Promise.all(contextWrites);
  }

  function fitItems(feedback) {
    return fitsContext(feedback) ? feedback : null;
  }

  // "auto" asks only on pages at least four viewports tall; "on" also counts touched items on a short page.
  function halfwayDue() {
    const { documentHeight, viewportHeight } = state.page;
    if (halfwayMode === "off" || state.halfwayRequested) return false;
    if (halfwayMode === "auto") return viewportHeight > 0 && documentHeight >= 4 * viewportHeight && observedMax >= 0.5;
    return observedMax >= 0.5 ||
      (viewportHeight > 0 && !scrollable && (!editing || !state.selection) &&
        namedItems.length > 0 && namedItems.filter(name => touchedNames.has(name)).length * 2 >= namedItems.length);
  }

  function saveProgress(checkHalfway = true) {
    const halfway = checkHalfway && !sending && context.displayMode === "fullscreen" && halfwayDue();
    if (halfway) state = { ...state, halfwayRequested: true };
    persist(state);
    if (halfway) void sendFeedback(true);
  }

  function change(next, checkHalfway = true) {
    const bounded = fitItems(next);
    if (!bounded) {
      actionStatus = "Feedback has reached T3’s storage limit.";
      showStatus();
      return false;
    }
    state = bounded;
    actionStatus = "";
    saveProgress(checkHalfway);
    renderFeedback();
    renderAssistantStatus();
    return true;
  }

  function updateGeometry({ documentHeight, viewportHeight, current, canScroll }) {
    if (!Number.isSafeInteger(documentHeight) || !Number.isSafeInteger(viewportHeight) ||
        documentHeight < 0 || viewportHeight < 0 || !Number.isFinite(current) ||
        current < 0 || current > 1) return;
    current = canScroll ? Math.floor(current * 10_000) / 10_000 : 0;
    observedMax = Math.max(observedMax, current);
    if (state.page.documentHeight === documentHeight && state.page.viewportHeight === viewportHeight &&
        state.scroll.current === current && scrollable === canScroll) return;
    scrollable = canScroll;
    const next = {
      ...state,
      page: { ...state.page, documentHeight, viewportHeight },
      scroll: { current, max: observedMax },
    };
    state = fitItems(next) ?? state;
    scrollDirty ||= latestWrite > 0 || observedMax > 0;
  }

  function flushScroll(checkHalfway = true) {
    clearTimeout(scrollTimer);
    scrollTimer = undefined;
    if (!scrollDirty && !(checkHalfway && observedMax >= 0.5 && halfwayDue())) return;
    lastScrollWrite = performance.now();
    saveProgress(checkHalfway);
  }

  function scheduleScroll() {
    if (!scrollDirty || scrollTimer !== undefined) return;
    const remaining = lastScrollWrite + 1_000 - performance.now();
    if (remaining <= 0) flushScroll();
    else scrollTimer = setTimeout(flushScroll, remaining);
  }

  function itemChangeTime() {
    newestItemChange = Math.max(performance.timeOrigin + performance.now(), newestItemChange + 0.001);
    return newestItemChange;
  }

  function updateItems(next, reports) {
    const items = new Map(Object.entries(next.items));
    for (const report of reports) {
      if (!report) continue;
      const { key, named, elementPath, ...value } = report;
      if (typeof key !== "string" || !key || typeof elementPath !== "string") continue;
      if (named) touchedNames.add(key);
      const hasNote = Boolean(items.get(key)?.hasNote) ||
        next.notes.some(entry => entry.elementPath === elementPath);
      items.delete(key);
      items.set(key, { ...value, named, hasNote, changedAt: itemChangeTime(), sent: false });
    }
    return { ...next, items: Object.fromEntries(items) };
  }

  function isSelection(selection) {
    return typeof selection?.elementPath === "string" && selection.elementPath.length > 0 &&
      selection.elementPath.length <= 512 && typeof selection.snippet === "string" &&
      selection.snippet.length <= 160 && Number.isSafeInteger(selection.viewportWidth) &&
      selection.viewportWidth > 0;
  }

  async function loadState(args) {
    const { path, title = "", version = "", halfway = "auto" } = args;
    halfwayMode = ["on", "off", "auto"].includes(halfway) ? halfway : "auto";
    const page = {
      path, title: title.trim() || path.split("/").at(-1), version: version.trim(),
      documentHeight: 0, viewportHeight: 0,
    };
    state = {
      path, title: page.title, version: page.version,
      page,
      scroll: { current: 0, max: 0 },
      items: {},
      halfwayRequested: false,
      notes: [],
      feedbackMarks: [],
      selection: null,
      draft: "",
    };
    storageKey = "mockup-kit:" + JSON.stringify([state.path, state.version]);
    try {
      const saved = JSON.parse(localStorage.getItem(storageKey));
      if (saved?.path === path && saved.version === state.version &&
          typeof saved.draft === "string" && Array.isArray(saved.notes) &&
          (saved.selection === null || isSelection(saved.selection))) {
        const items = Object.fromEntries(Object.entries(saved.items ?? {}).filter(([, item]) =>
          item && typeof item === "object" && Number.isFinite(item.changedAt)));
        const max = saved.scroll?.max;
        observedMax = Number.isFinite(max) && max >= 0 && max <= 1 ? max : 0;
        state = { ...state, ...saved, items, title: page.title, page, scroll: { current: 0, max: observedMax } };
        state.feedbackMarks = Array.isArray(saved.feedbackMarks)
          ? saved.feedbackMarks.filter(Number.isSafeInteger).slice(-2) : [];
        delete state.recreated;
        for (const [key, item] of Object.entries(items)) {
          newestItemChange = Math.max(newestItemChange, item.changedAt);
          if (item.named) touchedNames.add(key);
        }
      }
    } catch {
      state = { ...state, recreated: true };
    }
    try {
      const result = await request("tools/call", { name: "mockup_state", arguments: { path, version: state.version } });
      const saved = result?.structuredContent?.state;
      if (saved?.path === path && saved.version === state.version && Array.isArray(saved.notes) &&
          (saved.savedAt ?? 0) >= (state.savedAt ?? 0)) {
        state = { ...state, ...saved, title: page.title, page };
        delete state.recreated;
        observedMax = state.scroll?.max ?? 0;
        for (const [key, item] of Object.entries(state.items ?? {})) {
          newestItemChange = Math.max(newestItemChange, item.changedAt ?? 0);
          if (item.named) touchedNames.add(key);
        }
      }
    } catch {
      saveStatus = "Could not restore saved review state.";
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
    syncStatusPolling();
  }

  function updateHost(changes) {
    const leaving = context.displayMode === "fullscreen" &&
      changes.displayMode !== undefined && changes.displayMode !== "fullscreen";
    if (leaving) {
      flushScroll(false);
      editing = false;
    }
    context = { ...context, ...changes };
    const root = document.documentElement;
    if (context.theme === "light" || context.theme === "dark") root.style.colorScheme = context.theme;
    for (const [name, value] of Object.entries(themeVariables(context.styles?.variables))) {
      if (name.startsWith("--") && typeof value === "string") root.style.setProperty(name, value);
    }
    render();
  }

  function addNote(checkHalfway = true) {
    const text = state.draft.trim();
    if (!text || !state.selection) return true;
    const { elementPath, snippet, viewportWidth, itemKey = elementPath, named = false } = state.selection;
    const next = { ...state, draft: "", selection: null, notes: [...state.notes, {
      number: state.notes.length + 1,
      path: state.path,
      version: state.version,
      elementPath, snippet, viewportWidth,
      text,
      sent: false,
    }] };
    if (named) touchedNames.add(itemKey);
    const previous = Object.hasOwn(state.items, itemKey) ? state.items[itemKey] : {};
    const item = { ...previous, named, hasNote: true, changedAt: itemChangeTime(), sent: false };
    return change(markFeedback({ ...next, items: { ...state.items, [itemKey]: item } }), checkHalfway);
  }

  async function sendFeedback(halfway) {
    const exit = !halfway;
    const feedbackThrough = state.feedbackMarks.at(-1) ?? 0;
    const unsentNotes = state.notes.filter(entry => !entry.sent);
    const unsentItems = Object.entries(state.items).filter(([, item]) => !item.sent);
    if (exit) editing = false;
    sending = true;
    renderFeedback();
    try {
      if (halfway || unsentNotes.length || unsentItems.length) {
        await waitForSaves();
        if (saveStatus) {
          actionStatus = "Not sent. Save feedback before sending.";
          return;
        }
        const notes = unsentNotes.map(({ sent, ...entry }) => entry);
        const json = JSON.stringify({ path: state.path, version: state.version, feedbackThrough, notes, stateFile: statePath(state) });
        const headingText = halfway ? heading(state) + " Halfway notice" : heading(state);
        const text = [headingText, json].join("\n");
        try {
          const reply = await request("ui/message", { role: "user", content: [{ type: "text", text }] }, 0);
          if (reply?.isError) throw new Error("T3 did not send the message.");
        } catch {
          actionStatus = halfway ? "Halfway notice was not sent. Done can send your feedback." :
            "Not sent. Your notes are still here.";
          return;
        }

        const acknowledged = { ...state.items };
        for (const [key, item] of unsentItems) {
          if (Object.hasOwn(acknowledged, key) && acknowledged[key] === item) {
            acknowledged[key] = { ...item, sent: true };
          }
        }
        state = {
          ...state,
          notes: state.notes.map(entry => unsentNotes.includes(entry) ? { ...entry, sent: true } : entry),
          items: acknowledged,
        };
        persist();
        await waitForSaves();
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

  function finish() {
    if (sending || !state || !addNote(false)) return;
    flushScroll(false);
    if (saveStatus) persist();
    void sendFeedback(false);
  }

  window.addEventListener("message", async event => {
    const message = event.data;
    if (event.source === preview.contentWindow && message?.type) {
      if (message.type === "mockup-kit/ready") {
        frameReady = true;
        updateGeometry(message);
        scheduleScroll();
        renderFeedback();
      } else if (message.type === "mockup-kit/geometry" && context.displayMode === "fullscreen") {
        updateGeometry(message);
        scheduleScroll();
      } else if (message.type === "mockup-kit/named-items" && Array.isArray(message.names)) {
        namedItems = message.names;
        if (touchedNames.size && context.displayMode === "fullscreen") {
          scrollDirty = true;
          scheduleScroll();
        }
      } else if (message.type === "mockup-kit/items" && Array.isArray(message.items) &&
          context.displayMode === "fullscreen") {
        updateGeometry(message);
        const next = updateItems(state, message.items);
        change(message.committed === true ? markFeedback(next) : next);
      } else if (message.type === "mockup-kit/selected" && editing && !sending) {
        if (isSelection(message.selection) && typeof message.item?.key === "string") {
          const { elementPath, snippet, viewportWidth } = message.selection;
          const { key: itemKey, named } = message.item;
          updateGeometry(message);
          const next = { ...state, selection: { elementPath, snippet, viewportWidth, itemKey, named } };
          change(updateItems(next, [message.item]), false);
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
          await loadState(message.params.arguments);
          render();
        }
        break;
      case "ui/notifications/host-context-changed":
        updateHost(message.params);
        break;
      case "ui/resource-teardown":
        flushScroll(false);
        if (state && saveStatus) persist();
        await waitForSaves();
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
    if (!editing && state.selection) saveProgress();
    renderFeedback();
  });
  editor.addEventListener("submit", event => {
    event.preventDefault();
    addNote();
  });
  note.addEventListener("input", () => {
    if (!change({ ...state, draft: note.value })) note.value = state.draft;
  });
  done.addEventListener("click", finish);
  window.addEventListener("pagehide", () => flushScroll(false));
  document.addEventListener("visibilitychange", syncStatusPolling);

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
