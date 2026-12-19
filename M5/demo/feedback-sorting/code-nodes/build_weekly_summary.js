// n8n Code node · "Build weekly summary" · Mode: Run Once for All Items
// Input: every row from the team sheets for the last 7 days. Output: ONE item = one email.
const rows = $input.all().map(i => i.json);
const count = (key) => rows.reduce((acc, r) => { acc[r[key]] = (acc[r[key]] || 0) + 1; return acc; }, {});
const bySentiment = count("sentiment");
const byTopic = count("topic");
const urgent = rows.filter(r => r.urgent);
const review = rows.filter(r => r.needs_review);
const avg = (rows.reduce((s, r) => s + Number(r.rating || 0), 0) / (rows.length || 1)).toFixed(1);

const lines = [
  `Nila Kart · customer feedback, last 7 days`,
  `Total: ${rows.length} · average rating ${avg} / 5`,
  `Sentiment: ` + Object.entries(bySentiment).map(([k, v]) => `${k} ${v}`).join(", "),
  `Topics: ` + Object.entries(byTopic).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${v}`).join(", "),
  `Urgent (${urgent.length}): ` + urgent.slice(0, 5).map(r => `${r.order_id} ${r.summary || r.message.slice(0, 40)}`).join(" | "),
  `Needs a human check: ${review.length}` + (review.length ? " (" + review.map(r => r.order_id).join(", ") + ")" : ""),
];
return [{ json: { subject: `Weekly feedback summary: ${rows.length} responses, ${urgent.length} urgent`, body: lines.join("\n"), counts: { bySentiment, byTopic } } }];
