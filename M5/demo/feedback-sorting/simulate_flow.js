// Runs the feedback-sorting workflow's logic end to end, outside n8n:
// CSV rows → Normalise → (LLM replies from the fixture file) → Check → Switch → team sheets → summary.
// Usage: node simulate_flow.js
const path = require("path");
const fs = require("fs");
const { runCodeNode, readCsv } = require("../../tools/n8n_stub");
const here = (f) => path.join(__dirname, f);

const rows = readCsv(here("../../data/feedback_nilakart.csv"));
const normalised = runCodeNode(here("code-nodes/normalise_feedback.js"), rows);
const fixture = JSON.parse(fs.readFileSync(here("../../data/llm_replies_fixture.json"), "utf8")).replies;
const llmItems = normalised.map((it) => ({ text: fixture[it.json.order_id] }));   // the LLM node's output: { text }
const checked = runCodeNode(here("code-nodes/check_classification.js"), llmItems, { "Normalise feedback": normalised });

// Switch node: route by topic (rules 0-3), anything else → "Other / review"
const sheets = { "Delivery team": [], "Product team": [], "Staff & service": [], "Pricing": [], "Other / review": [] };
const route = { delivery: "Delivery team", product: "Product team", staff: "Staff & service", price: "Pricing" };
for (const it of checked) sheets[route[it.json.topic] || "Other / review"].push(it.json);

console.log(`Read ${rows.length} feedback rows`);
console.log(`Check LLM output: ${checked.filter(i => i.json.check === "ok").length} ok, ${checked.filter(i => i.json.needs_review).length} sent to fallback`);
for (const it of checked.filter(i => i.json.needs_review)) console.log(`  ${it.json.order_id}  ${it.json.check}`);
console.log("Rows written per team sheet:");
for (const [k, v] of Object.entries(sheets)) console.log(`  ${k.padEnd(16)} ${v.length}`);
const alerts = checked.filter((i) => i.json.sentiment === "negative" || (i.json.needs_review && i.json.urgent));
console.log(`Telegram alerts (negative or unchecked-and-urgent): ${alerts.length}`);
const summary = runCodeNode(here("code-nodes/build_weekly_summary.js"), checked.map((i) => i.json))[0].json;
console.log("\nWeekly summary email\nSubject: " + summary.subject + "\n" + summary.body);
