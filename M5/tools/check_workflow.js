// Lints an exported n8n workflow before you commit it. Usage: node check_workflow.js file.json [more.json]
// Checks: valid JSON, unique node names, every connection points at a real node, there is a trigger,
// every node is reachable from a trigger, Code-node JavaScript at least parses, and no secrets are pasted in.
const fs = require("fs");
const TRIGGER = /Trigger$|\.webhook$|\.manualTrigger$|\.chatTrigger$|\.formTrigger$/;
const SECRET_KEYS = /^(apiKey|api_key|password|accessToken|token|secret|clientSecret|botToken)$/i;
let failed = 0;

function scanSecrets(obj, where, found) {
  if (obj && typeof obj === "object") for (const [k, v] of Object.entries(obj)) {
    if (SECRET_KEYS.test(k) && typeof v === "string" && v && !/REPLACE|PASTE/.test(v)) found.push(`${where}.${k}`);
    if (typeof v === "string" && /(sk-ant-|sk-[A-Za-z0-9]{20,}|\d{8,10}:[A-Za-z0-9_-]{30,})/.test(v)) found.push(`${where}.${k} (looks like a key)`);
    scanSecrets(v, `${where}.${k}`, found);
  }
}

for (const file of process.argv.slice(2)) {
  const problems = [];
  let w;
  try { w = JSON.parse(fs.readFileSync(file, "utf8")); } catch (e) { console.log(`FAIL ${file}: not valid JSON (${e.message})`); failed++; continue; }
  const names = w.nodes.map((n) => n.name);
  const dup = names.filter((n, i) => names.indexOf(n) !== i);
  if (dup.length) problems.push(`duplicate node names: ${dup.join(", ")}`);
  const edges = [];
  for (const [from, byType] of Object.entries(w.connections || {})) {
    if (!names.includes(from)) problems.push(`connection from missing node "${from}"`);
    for (const outs of Object.values(byType)) for (const out of outs) for (const c of out) {
      if (!names.includes(c.node)) problems.push(`connection to missing node "${c.node}"`);
      edges.push([from, c.node]);
    }
  }
  const triggers = w.nodes.filter((n) => TRIGGER.test(n.type)).map((n) => n.name);
  if (!triggers.length) problems.push("no trigger node");
  // reachability: follow edges both ways for sub-nodes (models, memory, tools attach INTO their parent)
  const seen = new Set(triggers);
  let grew = true;
  while (grew) { grew = false; for (const [a, b] of edges) {
    if (seen.has(a) && !seen.has(b)) { seen.add(b); grew = true; }
    if (seen.has(b) && !seen.has(a) && /langchain\.(lm|memory)|Tool$/.test(w.nodes.find((n) => n.name === a)?.type || "")) { seen.add(a); grew = true; } } }
  const orphans = names.filter((n) => !seen.has(n));
  if (orphans.length) problems.push(`not connected to a trigger: ${orphans.join(", ")}`);
  for (const n of w.nodes.filter((n) => n.type === "n8n-nodes-base.code")) {
    try { new Function("$input", "$", "$json", n.parameters.jsCode); } catch (e) { problems.push(`Code node "${n.name}" does not parse: ${e.message}`); }
  }
  const secrets = []; scanSecrets(w, "workflow", secrets);
  if (secrets.length) problems.push(`possible secrets: ${secrets.join(", ")}`);
  if (problems.length) { failed++; console.log(`FAIL ${file}\n  - ` + problems.join("\n  - ")); }
  else console.log(`ok   ${file}  (${w.nodes.length} nodes, trigger: ${triggers.join(", ")})`);
}
process.exit(failed ? 1 : 0);
