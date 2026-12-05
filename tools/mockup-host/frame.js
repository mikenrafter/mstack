"use strict";

function installMockupFeedback() {
  let annotations = { enabled: false, selected: null, pins: [] };
  let drawing = 0;

  const layer = document.createElement("div");
  const overlay = layer.attachShadow({ mode: "open" });
  const markers = document.createElement("div");
  overlay.append(markers);
  layer.style.cssText = "all:initial!important;position:fixed!important;inset:0!important;" +
    "pointer-events:none!important;z-index:2147483647!important";

  function elementPath(element) {
    const segments = [];
    for (let node = element; node; node = node.parentElement) {
      if (node.id) {
        const id = "#" + CSS.escape(node.id);
        if (document.querySelectorAll(id).length === 1) {
          segments.unshift(id);
          break;
        }
      }
      const name = CSS.escape(node.localName);
      const siblings = node.parentElement?.children ?? [node];
      const sameType = Array.from(siblings).filter(sibling => sibling.localName === node.localName);
      segments.unshift(sameType.length === 1 ? name : name + ":nth-of-type(" + (sameType.indexOf(node) + 1) + ")");
    }
    return segments.join(" > ");
  }

  const controlSelector = "input, select, textarea, details";
  const touchedRadios = new Set();
  const touchedDetails = new WeakSet();
  const lastControlState = new WeakMap();

  function namedTarget(element) {
    return (element.dataset.for && document.getElementById(element.dataset.for)) || element;
  }

  function namedControl(element) {
    if (element.dataset.name) return element;
    if (element.id) {
      return document.querySelector('[data-name][data-for="' + CSS.escape(element.id) + '"]');
    }
    return null;
  }

  function itemState(element, named) {
    const path = elementPath(element);
    const item = { key: named?.dataset.name || path, named: Boolean(named?.dataset.name), elementPath: path };
    if (element.matches("input[type=checkbox], input[type=radio]")) {
      item.checked = element.checked;
      if (element.type === "radio") touchedRadios.add(element);
    } else if (element.matches("details")) {
      item.open = element.open;
      touchedDetails.add(element);
    } else if (element.matches("select[multiple]")) {
      item.value = Array.from(element.selectedOptions, option => option.value);
    } else if (element.matches("input, select, textarea, button")) {
      item.value = element.value;
    }
    return item;
  }

  function geometry() {
    const root = document.scrollingElement || document.documentElement;
    const documentHeight = root.scrollHeight;
    const viewportHeight = root.clientHeight;
    const range = documentHeight - viewportHeight;
    const current = range > 0 ? Math.min(1, Math.max(0, root.scrollTop / range)) : 0;
    const overflow = getComputedStyle(document.documentElement).overflowY;
    const bodyOverflow = getComputedStyle(document.body).overflowY;
    const canScroll = range >= 24 && !["hidden", "clip"].includes(overflow) &&
      !(overflow === "visible" && ["hidden", "clip"].includes(bodyOverflow));
    return { documentHeight, viewportHeight, current, canScroll };
  }

  function reportGeometry(type = "mockup-kit/geometry") {
    parent.postMessage({ type, ...geometry() }, "*");
  }

  function reportItems(items, committed = false) {
    parent.postMessage({ type: "mockup-kit/items", items, committed, ...geometry() }, "*");
  }

  function controlChanged(event) {
    const control = event.target;
    if (!(control instanceof Element) || !control.matches(controlSelector)) return;
    if (control.matches("details") && !touchedDetails.has(control)) return;
    const controls = [control];
    if (control.matches("input[type=radio]")) {
      for (const radio of touchedRadios) {
        if (!radio.isConnected) touchedRadios.delete(radio);
        else if (radio !== control && control.name && radio.name === control.name &&
            radio.form === control.form) controls.push(radio);
      }
    }
    const changed = [];
    for (const element of controls) {
      const item = itemState(element, namedControl(element));
      const serialized = JSON.stringify(item);
      if (serialized === lastControlState.get(element)) continue;
      lastControlState.set(element, serialized);
      changed.push(item);
    }
    const named = Boolean(namedControl(control)?.dataset.name);
    const discrete = control.matches("select, input[type=checkbox], input[type=radio]");
    const committed = named && (discrete ? changed.length > 0 : event.type === "change");
    if (changed.length || committed) reportItems(changed, committed);
  }

  function select(event) {
    const element = event.target;
    if (!(element instanceof Element) || element === layer) return;
    if (!annotations.enabled) {
      const summary = element.closest("summary");
      const disclosure = summary?.parentElement;
      if (disclosure?.matches("details")) touchedDetails.add(disclosure);
      if (element.matches("details") && !element.querySelector(":scope > summary")) touchedDetails.add(element);
      const named = element.closest("[data-name]");
      const target = named ? namedTarget(named) : element.closest("button");
      if (target && !target.matches(controlSelector)) reportItems([itemState(target, named)]);
      return;
    }
    event.preventDefault();
    event.stopImmediatePropagation();
    // A mock-up names its parts with data-name; data-for points a label at the shape it names.
    const named = element.closest("[data-name]") || (element.matches(controlSelector) ? namedControl(element) : null);
    const target = named ? namedTarget(named) : element;
    const snippet = named?.dataset.name || element.getAttribute("aria-label") || element.innerText ||
      element.getAttribute("alt") || element.textContent || element.localName;
    parent.postMessage({
      type: "mockup-kit/selected",
      item: itemState(target, named),
      ...geometry(),
      selection: {
        elementPath: elementPath(target),
        snippet: snippet.replace(/\s+/g, " ").trim().slice(0, named ? 160 : 80) || element.localName,
        viewportWidth: innerWidth,
      },
    }, "*");
  }

  function blockActivation(event) {
    if (!annotations.enabled) return;
    if (event.type.startsWith("key") && ![" ", "Enter"].includes(event.key)) return;
    event.stopImmediatePropagation();
    if (["submit", "contextmenu", "auxclick"].includes(event.type)) event.preventDefault();
  }

  function draw() {
    drawing = 0;
    markers.replaceChildren();
    const offsets = new Map();
    function mark(selector, number) {
      let element;
      try {
        element = document.querySelector(selector);
      } catch {
        return;
      }
      if (!element?.getClientRects().length) return;
      const { top, right, bottom, left, width, height } = element.getBoundingClientRect();
      if (bottom <= 0 || top >= innerHeight || right <= 0 || left >= innerWidth) return;
      const marker = document.createElement("span");
      marker.style.cssText = "position:absolute;box-sizing:border-box;color:HighlightText;";
      if (number === undefined) {
        Object.assign(marker.style, {
          left: left + "px", top: top + "px", width: width + "px", height: height + "px",
          outline: "2px solid Highlight", outlineOffset: "1px",
        });
      } else {
        const offset = offsets.get(selector) ?? 0;
        offsets.set(selector, offset + 1);
        marker.textContent = number;
        marker.setAttribute("aria-label", "Feedback note " + number);
        Object.assign(marker.style, {
          left: Math.max(0, Math.min(right, innerWidth) - 22 - offset * 23) + "px",
          top: Math.max(0, top - 8) + "px",
          minWidth: "20px", height: "20px", padding: "0 3px", borderRadius: "10px",
          background: "Highlight", textAlign: "center", font: "700 12px/20px system-ui",
        });
      }
      markers.append(marker);
    }
    if (annotations.selected) mark(annotations.selected);
    for (const { elementPath, number } of annotations.pins) mark(elementPath, number);
  }

  function scheduleDraw() {
    if (drawing === 0) drawing = requestAnimationFrame(draw);
  }

  window.addEventListener("click", select, true);
  for (const name of ["input", "change", "toggle"]) {
    window.addEventListener(name, controlChanged, true);
  }
  for (const name of ["pointerdown", "pointerup", "mousedown", "mouseup", "touchstart", "touchend",
    "keydown", "keyup", "submit", "contextmenu", "auxclick"]) {
    window.addEventListener(name, blockActivation, true);
  }

  window.addEventListener("message", event => {
    if (event.source !== parent || event.data?.type !== "mockup-kit/annotations") return;
    annotations = event.data;
    scheduleDraw();
  });

  window.addEventListener("scroll", scheduleDraw, true);
  window.addEventListener("scroll", () => reportGeometry());
  window.addEventListener("resize", scheduleDraw);
  window.addEventListener("resize", () => reportGeometry());
  window.addEventListener("DOMContentLoaded", () => {
    document.documentElement.append(layer);
    let previousNames;
    function reportNamedItems() {
      const names = [...new Set(Array.from(document.querySelectorAll("[data-name]"),
        element => element.dataset.name).filter(Boolean))];
      const serialized = JSON.stringify(names);
      if (serialized === previousNames) return;
      previousNames = serialized;
      parent.postMessage({ type: "mockup-kit/named-items", names }, "*");
    }
    new MutationObserver(scheduleDraw).observe(document.body, {
      subtree: true, childList: true, attributes: true, characterData: true,
    });
    new MutationObserver(reportNamedItems).observe(document.body, {
      subtree: true, childList: true, attributes: true, attributeFilter: ["data-name"],
    });
    const dimensions = new ResizeObserver(() => {
      scheduleDraw();
      reportGeometry();
    });
    dimensions.observe(document.body);
    dimensions.observe(document.documentElement);
    reportNamedItems();
    reportGeometry("mockup-kit/ready");
  }, { once: true });
}

// T3 sends MCP Apps style names (--color-background-primary, ...); mock-ups and the shell use T3's own theme
// names (--background, --card, ...), the ones html_render pages get. Keep both.
const THEME_ALIASES = {
  "--background": "--color-background-primary",
  "--card": "--color-background-secondary",
  "--popover": "--color-background-secondary",
  "--muted": "--color-background-tertiary",
  "--secondary": "--color-background-tertiary",
  "--foreground": "--color-text-primary",
  "--card-foreground": "--color-text-primary",
  "--popover-foreground": "--color-text-primary",
  "--secondary-foreground": "--color-text-primary",
  "--muted-foreground": "--color-text-secondary",
  "--border": "--color-border-primary",
  "--input": "--color-border-secondary",
  "--ring": "--color-ring-primary",
  "--radius": "--border-radius-md",
};

function themeVariables(variables) {
  const all = { ...(variables || {}) };
  for (const [name, source] of Object.entries(THEME_ALIASES)) {
    if (all[name] === undefined && typeof all[source] === "string") all[name] = all[source];
  }
  return all;
}

function mockupDocument(markup, variables, scheme) {
  const page = new DOMParser().parseFromString(markup, "text/html");
  // A chat mock-up wraps itself in <details> so it collapses in a thread; full screen shows it open, without the wrapper's summary.
  const bodyContent = Array.from(page.body.children).filter(element => !element.matches("script, style, template"));
  const wrapper = bodyContent.length === 1 && bodyContent[0].matches("details:not([id], [data-name])") && bodyContent[0];
  if (wrapper) {
    wrapper.open = true;
    wrapper.querySelector(":scope > summary")?.remove();
  }
  const theme = page.createElement("style");
  const vars = Object.entries(themeVariables(variables))
    .filter(([name]) => /^--[a-z0-9-]+$/.test(name))
    .map(([name, value]) => name + ":" + String(value).replace(/[;{}<>]/g, "") + ";").join("");
  // Full screen has no thread behind it: paint the theme's own background, and match its colour scheme so the
  // browser does not lay an opaque light canvas under the frame.
  const colorScheme = scheme === "light" || scheme === "dark" ? scheme : "light dark";
  theme.textContent = ":root{" + vars + "color-scheme:" + colorScheme + "}html,body{background:var(--background,Canvas)}";
  page.head.prepend(theme);
  const feedback = page.createElement("script");
  feedback.textContent = "(" + installMockupFeedback.toString() + ")()";
  page.head.prepend(feedback);
  const doctype = page.doctype ? new XMLSerializer().serializeToString(page.doctype) : "";
  return new Blob([doctype, page.documentElement.outerHTML], { type: "text/html;charset=utf-8" });
}
