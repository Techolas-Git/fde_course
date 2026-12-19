// Runs the JavaScript of an n8n Code node outside n8n, with a small stand-in for
// $input, $json and $("Node name"). Good for testing logic; it is NOT n8n itself.
const fs = require("fs");

function runCodeNode(codeFile, inputItems, refs = {}, mode = "all") {
  const code = fs.readFileSync(codeFile, "utf8");
  const wrap = (arr) => arr.map((j) => (j && j.json ? j : { json: j }));
  const items = wrap(inputItems);
  const $ = (name) => {
    if (!(name in refs)) throw new Error(`Node "${name}" not found (no output given to the stub)`);
    const r = wrap(refs[name]);
    return { all: () => r, first: () => r[0], item: r[0] };
  };
  if (mode === "each") {
    // "Run Once for Each Item": $json is the current item; code returns one object
    return items.map((it) => {
      const fn = new Function("$input", "$json", "$", code);
      const res = fn({ item: it, all: () => items }, it.json, $);
      return res && res.json ? res : { json: res };
    });
  }
  const fn = new Function("$input", "$", code);
  return fn({ all: () => items, first: () => items[0] }, $);
}

function readCsv(file) {
  // tiny CSV reader: handles quoted fields with commas
  const lines = fs.readFileSync(file, "utf8").trim().split(/\r?\n/);
  const split = (l) => { const o = []; let cur = "", q = false;
    for (const ch of l) { if (ch === '"') q = !q; else if (ch === "," && !q) { o.push(cur); cur = ""; } else cur += ch; }
    o.push(cur); return o; };
  const head = split(lines[0]);
  return lines.slice(1).map((l) => Object.fromEntries(split(l).map((v, i) => [head[i], v])));
}

module.exports = { runCodeNode, readCsv };

if (require.main === module) {
  // node n8n_stub.js <code.js> <input.json>
  const [code, input] = process.argv.slice(2);
  console.log(JSON.stringify(runCodeNode(code, JSON.parse(fs.readFileSync(input, "utf8"))), null, 2));
}
