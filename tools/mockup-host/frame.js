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

  function select(event) {
    if (!annotations.enabled) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    const element = event.target;
    if (!(element instanceof Element) || element === layer) return;
    // A mock-up names its parts with data-name; data-for points a label at the shape it names.
    const named = element.closest("[data-name]");
    const target = (named?.dataset.for && document.getElementById(named.dataset.for)) || named || element;
    const snippet = named?.dataset.name || element.getAttribute("aria-label") || element.innerText ||
      element.getAttribute("alt") || element.textContent || element.localName;
    parent.postMessage({
      type: "mockup-kit/selected",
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
  window.addEventListener("resize", scheduleDraw);
  window.addEventListener("DOMContentLoaded", () => {
    document.documentElement.append(layer);
    new MutationObserver(scheduleDraw).observe(document.body, {
      subtree: true, childList: true, attributes: true, characterData: true,
    });
    new ResizeObserver(scheduleDraw).observe(document.body);
    parent.postMessage({ type: "mockup-kit/ready" }, "*");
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
  page.querySelectorAll("details").forEach(details => { details.open = true; });
  page.querySelectorAll("body > details > summary").forEach(summary => { summary.remove(); });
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
