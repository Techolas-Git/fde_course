// Run an n8n Code-node file outside n8n, with stand-ins for $input, $json, $('Node'), $env.
//   node tools/n8n_stub.js n8n/code/normalise.js data/enquiries.json
//   node tools/n8n_stub.js n8n/code/check_llm.js llm_replies.json --each --ref Normalise=normalised.json
//   node tools/n8n_stub.js n8n/code/verify_lead_signature.js items.json --env LEAD_WEBHOOK_SECRET=...
// Input file: a JSON array; plain objects become items {json: obj}; objects with a "json" key are used as-is.
const fs = require("fs");
const args = process.argv.slice(2);
const [file, input] = args;
const each = args.includes("--each");
const env = { ...process.env };
const refs = {};
args.forEach((a, i) => {
  if (a === "--env") { const [k, ...v] = args[i + 1].split("="); env[k] = v.join("="); }
  if (a === "--ref") { const [k, f] = args[i + 1].split("="); refs[k] = JSON.parse(fs.readFileSync(f, "utf8")).map(x => (x.json ? x : { json: x })); }
});
const items = JSON.parse(fs.readFileSync(input, "utf8")).map(x => (x.json ? x : { json: x }));
const src = fs.readFileSync(file, "utf8");
const run = new Function("$input", "$json", "$", "$env", "require", "$item", `return (async () => {\n${src}\n})();`);
(async () => {
  let out = [];
  if (each) {
    for (let i = 0; i < items.length; i++) {
      const $ = (name) => ({ item: refs[name][i], all: () => refs[name] });
      const r = await run({ all: () => items, item: items[i] }, items[i].json, $, env, require, items[i]);
      out.push(...(Array.isArray(r) ? r : [r]));
    }
  } else {
    const $ = (name) => ({ all: () => refs[name] });
    out = await run({ all: () => items }, items[0] && items[0].json, $, env, require);
  }
  console.log(JSON.stringify(out.map(o => o.json), null, process.argv.includes("--compact") ? 0 : 1));
})();
