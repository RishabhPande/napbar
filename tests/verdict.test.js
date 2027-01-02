// Run with: node --test tests/verdict.test.js
const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");

const html = fs.readFileSync(path.join(__dirname, "..", "index.html"), "utf8");
const script = html.split("<script>")[1].split("</script>")[0];

// Run the page script against a stand-in DOM, then move the slider.
function page() {
  const byId = {};
  const node = () => ({
    style: {}, listeners: {},
    appendChild(child) { if (child.id) byId[child.id] = child; },
    addEventListener(type, fn) { this.listeners[type] = fn; },
  });
  const document = {
    getElementById: id => (byId[id] = byId[id] || node()),
    createElement: node,
    createTextNode: node,
  };
  new Function("document", script)(document);
  return {
    at(minutes) {
      byId.wake.listeners.input({ target: { value: String(minutes) } });
      return {
        chart: parseInt(byId.chartpct.textContent, 10),
        verdict: byId.verdict.textContent,
      };
    },
    toggle(key, checked) {
      const box = byId["t_" + key];
      box.checked = checked;
      box.listeners.change();
    },
  };
}

test("a missed window is not described as looking right", () => {
  const p = page();
  p.toggle("belly", false);
  p.toggle("noise", false);
  const out = p.at(280);
  assert.ok(out.chart < 50);
  assert.match(out.verdict, /already off/);
  assert.doesNotMatch(out.verdict, /looks right/);
});

test("a good window in a bad room keeps the original line", () => {
  const p = page();
  p.toggle("sibsing", true);
  const out = p.at(150);
  assert.ok(out.chart >= 50);
  assert.match(out.verdict, /window looks right and the room is wrong/);
});

test("no slider position says the window looks right when the chart is under 50%", () => {
  const p = page();
  for (const key of ["belly", "dark", "noise"]) p.toggle(key, false);
  p.toggle("teeth", true);
  for (let minutes = 60; minutes <= 300; minutes += 5) {
    const out = p.at(minutes);
    if (out.chart < 50) assert.doesNotMatch(out.verdict, /looks right/, minutes + " min");
  }
});
