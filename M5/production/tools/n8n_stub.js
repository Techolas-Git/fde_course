// Run an n8n Code node's JavaScript outside n8n (a stand-in for $input, $json, $() and $getWorkflowStaticData).
//   node tools/n8n_stub.js <workflow.json> "<node name>" <fixture.json>
// fixture.json: { "input": [ {...json...}, ... ], "nodes": { "Other node": [ {...}, ... ] }, "static": {...} }
const fs = require("fs");
function runCodeNode(wf, nodeName, fx, staticData = {}) {
  const node = wf.nodes.find((n) => n.name === nodeName);
  if (!node) throw new Error("no node " + nodeName);
  const wrap = (arr) => (arr || []).map((j) => ({ json: j }));
  const input = wrap(fx.input);
  const $input = { all: () => input, first: () => input[0], item: input[0] };
  const $ = (name) => ({ all: () => wrap((fx.nodes || {})[name]), first: () => wrap((fx.nodes || {})[name])[0] });
  const $getWorkflowStaticData = () => staticData;
  const fn = new Function("$input", "$", "$json", "$getWorkflowStaticData", node.parameters.jsCode);
  return fn($input, $, input[0] && input[0].json, $getWorkflowStaticData);
}
module.exports = { runCodeNode };
if (require.main === module) {
  const [wfPath, nodeName, fxPath] = process.argv.slice(2);
  const out = runCodeNode(JSON.parse(fs.readFileSync(wfPath)), nodeName, JSON.parse(fs.readFileSync(fxPath)));
  console.log(JSON.stringify(out.map((i) => i.json), null, 1));
}
