"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const [page, mode] = process.argv.slice(2);
const markup = fs.readFileSync(page, "utf8");
const script = markup.slice(markup.indexOf("const PAGE_META="), markup.lastIndexOf("</script>"));
let handler, copied, legacyCalls = 0, reset, helper;
const button = {textContent: "Copy state", addEventListener: (_, fn) => { handler = fn; }};
const status = {textContent: ""};
const manual = {hidden: true};
const text = {value: "", focus() {}, select() { this.selected = true; }};
const nodes = {"#copy-state": button, "#copy-status": status, "#copy-manual": manual, "#copy-text": text};
const controls = [
  {dataset: {name: "decision"}, type: "select-one", value: "Discuss"},
  {dataset: {name: "decision--discuss"}, type: "checkbox", checked: true},
  {dataset: {name: "decision-discussion"}, type: "textarea", value: "Changed in the live DOM"},
  {dataset: {name: "tool-reviewed"}, type: "select-one", value: "Done", hidden: true},
  {dataset: {name: "clarification-answer"}, type: "textarea", value: "Answered"},
];
const before = JSON.stringify(controls);
const document = {
  querySelector: key => nodes[key], querySelectorAll: () => controls,
  activeElement: {focus() {}}, getSelection: () => null,
  createElement: () => (helper = {style: {}, setAttribute() {}, select() {}, remove() {}}),
  body: {append() {}},
  execCommand: command => {assert.equal(command, "copy");legacyCalls++;return mode === "legacy";},
};
vm.runInNewContext(script, {
  document, navigator: {clipboard: {writeText: async value => {
    if (mode !== "clipboard") throw Error("Clipboard unavailable"); copied = value;
  }}},
  location: {pathname: "/ignored-frame.html"},
  setTimeout: (fn, delay) => { assert.equal(delay, 1500); reset = fn; }, clearTimeout() {},
});
(async () => {
  await handler();
  assert.equal(JSON.stringify(controls), before, "Copy must not change owner fields");
  assert.equal(legacyCalls, mode === "clipboard" ? 0 : 1);
  assert.equal(manual.hidden, mode !== "manual");
  assert.equal(button.textContent, mode === "manual" ? "Copy state" : "Copied");
  if (mode === "manual") assert.equal(text.selected, true);
  if (reset) {reset();assert.equal(button.textContent, "Copy state");}
  const block = copied || (mode === "manual" ? text.value : helper.value);
  assert.match(block.split("\n")[0], /Weekly review.*v2.*review-v2.html.*\d{4}-\d{2}-\d{2}T/);
  const state = JSON.parse(block.split("```json\n")[1].split("\n```")[0]);
  assert.equal(state.v2.path, "/research/review-v2.html");
  for (const item of Object.values(state.v2.items)) {
    assert.equal(item.named, true); assert.equal(typeof item.changedAt, "number");
  }
  process.stdout.write(JSON.stringify(state));
})().catch(error => {console.error(error);process.exitCode = 1;});
