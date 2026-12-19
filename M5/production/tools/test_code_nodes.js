// Tests for the Code nodes inside the M5.11–M5.15 n8n exports.  node tools/test_code_nodes.js
const fs = require("fs");
const assert = require("assert");
const { runCodeNode } = require("./n8n_stub");
const load = (p) => JSON.parse(fs.readFileSync(__dirname + "/../n8n/workflows/" + p));
let n = 0;
const ok = (msg) => console.log(`PASS ${++n}. ${msg}`);

// error workflow: one alert per incident
const err = load("error_workflow.json");
const store = {};
const failure = (msg, node = "CRM upsert") => ({ input: [{ workflow: { id: "7", name: "Lead intake" },
  execution: { id: "41" + Math.random(), url: "https://n8n.example.in/workflow/7/executions/41", lastNodeExecuted: node, error: { message: msg } } }] });
let r = runCodeNode(err, "Build alert + group repeats", failure("401 - The OAuth token used to make this call expired."), store)[0].json;
assert.strictEqual(r.send, true); ok("first failure sends an alert:\n" + r.text.split("\n").map((l) => "     " + l).join("\n"));
for (let i = 0; i < 49; i++) r = runCodeNode(err, "Build alert + group repeats", failure("401 - The OAuth token used to make this call expired."), store)[0].json;
assert.strictEqual(r.send, false); assert.strictEqual(r.count, 50); ok("49 more of the same failure: no new alerts, count = " + r.count);
r = runCodeNode(err, "Build alert + group repeats", failure("ETIMEDOUT", "LLM qualify"), store)[0].json;
assert.strictEqual(r.send, true); ok("a different failure (LLM timeout) is a new incident: alert sent");

// reconciliation
const rec = load("daily_reconciliation.json");
const pages = [{ results: [{ id: "F-1", submittedAt: "2026-12-02T09:00:00+05:30", phone: "98470 12345", name: "Anjali Nair", email: "a@example.in", course: "Data Analytics" },
  { id: "F-2", submittedAt: "2026-12-02T09:05:00+05:30", phone: "0919847099999", name: "Arjun Menon", email: "b@example.in", course: "Tally & GST" }], paging: { next: { after: "x" } } },
  { results: [{ id: "F-3", submittedAt: "2026-12-02T09:10:00+05:30", phone: "12345", name: "Gokul P", email: "c@example.in", course: "Python Basics" }] }];
const subs = runCodeNode(rec, "Split + normalise phones", { input: pages }).map((i) => i.json);
assert.deepStrictEqual(subs.map((s) => s.phone_norm), ["+919847012345", "+919847099999", null]);
ok("2 pages flattened to 3 submissions; phones -> " + JSON.stringify(subs.map((s) => s.phone_norm)));
const missing = runCodeNode(rec, "Keep missing only", { input: [{ total: 1 }, { total: 0 }, { total: 0 }], nodes: { "Split + normalise phones": subs } }).map((i) => i.json.id);
assert.deepStrictEqual(missing, ["F-2"]); ok("missing from CRM (bad phone F-3 skipped, left for a human): " + missing.join(", "));
let rep = runCodeNode(rec, "Build report + new checkpoint", { input: [], nodes: { "Split + normalise phones": subs, "CRM upsert missing": [{ results: [{ id: "1201" }] }], "Read checkpoint": [{ cursor: "" }] } })[0].json;
assert.ok(rep.text.includes("fixed: 1")); assert.strictEqual(rep.cursor, "2026-12-02T09:10:00+05:30|F-3");
ok("report + checkpoint:\n     " + rep.text.replace(/\n/g, "\n     ") + "\n     cursor -> " + rep.cursor);
rep = runCodeNode(rec, "Build report + new checkpoint", { input: [], nodes: { "Split + normalise phones": subs, "CRM upsert missing": [{}], "Read checkpoint": [{ cursor: "" }] } })[0].json;
assert.ok(rep.text.includes("fixed: 0")); ok("nothing missing: the empty item from alwaysOutputData is not counted (fixed: 0)");
console.log(`\n${n} passed`);
