// Execute redirects with browser-like location values, without analytics.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const output = path.resolve(__dirname, "../_site");

function execute(html, pathname, search, hash) {
  const destinations = [];
  const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
  const window = { location: { pathname, search, hash, replace: (url) => destinations.push(url) } };
  vm.runInNewContext(script, { window });
  return destinations;
}

const queries = ["", "?utm_source=google&gclid=abc%2B123", "?lead_type=corporate&utm_campaign=NYC%20Events"];
const fragments = ["", "#brand-activations", "#contact"];
let cases = 0;
for (const file of fs.readdirSync(output).filter((name) => name.endsWith(".html") && name !== "thank-you.html")) {
  const html = fs.readFileSync(path.join(output, file), "utf8");
  const target = new URL(html.match(/rel="canonical" href="([^"]+)"/)[1]).pathname;
  for (const search of queries) {
    for (const hash of fragments) {
      assert.deepEqual(execute(html, "/" + file, search, hash), [target + search + hash]);
      cases += 1;
    }
  }
}
const home = fs.readFileSync(path.join(output, "index.html"), "utf8");
assert.deepEqual(execute(home, "/", "?utm_source=google", "#contact"), []);
console.log(`Checked ${cases} legacy redirects: destinations, tracking parameters, fragments, and no homepage loop.`);
