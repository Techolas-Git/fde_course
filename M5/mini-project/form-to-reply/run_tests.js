// Runs the 10 test submissions through Check enquiry → (fake LLM) → Check reply, like the n8n workflow.
// Usage: node run_tests.js      (prints one line per submission + the Evals table for your README)
const path = require("path");
const { runCodeNode } = require("../../tools/n8n_stub");
const fakeLlm = require("./fake_llm");
const subs = require("../../data/test_submissions.json");

const checked = runCodeNode(path.join(__dirname, "code-nodes/check_enquiry.js"), subs);
const emailable = checked.filter((i) => i.json.can_email);
const llmOut = emailable.map((i) => fakeLlm(i.json, subs.find((s) => s.id === i.json.id).note));
const replies = runCodeNode(path.join(__dirname, "code-nodes/check_reply.js"), llmOut, { "Check enquiry": emailable });

console.log("id   lang  problems                   action");
for (const c of checked) {
  const r = replies.find((x) => x.json.id === c.json.id);
  const action = !c.json.can_email ? "NO EMAIL · log as bad_email"
    : `email (${r.json.reply_source}${r.json.reply_check !== "ok" ? ": " + r.json.reply_check : ""})`;
  console.log(`${c.json.id}  ${c.json.language}    ${(c.json.problems.join(",") || "-").padEnd(26)} ${action}`);
}
const sent = replies.length, tmpl = replies.filter((r) => r.json.reply_source === "template").length;
console.log(`\nSummary: ${subs.length} submissions · ${sent} emails · ${tmpl} used the template · ${subs.length - sent} not emailed`);
