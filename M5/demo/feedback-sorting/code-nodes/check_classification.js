// n8n Code node · "Check LLM output" · Mode: Run Once for All Items
// Never trust the LLM blindly: parse, check every field, fall back if anything is wrong.
const SENTIMENTS = ["positive", "neutral", "negative"];
const TOPICS = ["delivery", "product", "staff", "price", "other"];
const originals = $("Normalise feedback").all();   // same order as the LLM's items

function parse(raw) {
  if (typeof raw !== "string" || raw.trim() === "") return { error: "no reply (timeout or LLM error)" };
  const cleaned = raw.trim().replace(/^```(?:json)?\s*/i, "").replace(/\s*```$/, "");
  try { return { data: JSON.parse(cleaned) }; }
  catch (e) { return { error: "not JSON" }; }
}

return $input.all().map((item, i) => {
  const base = originals[i].json;
  const { data, error } = parse(item.json.text);
  let problem = error;
  if (!problem && !SENTIMENTS.includes(data.sentiment)) problem = `bad sentiment: ${data.sentiment}`;
  if (!problem && !TOPICS.includes(data.topic)) problem = `bad topic: ${data.topic}`;
  if (problem) {
    // Fallback: keep the feedback, send it to a person, never drop it.
    return { json: { ...base, sentiment: "unknown", topic: "other", summary: "",
      urgent: base.rating <= 2, needs_review: true, check: problem } };
  }
  return { json: { ...base, sentiment: data.sentiment, topic: data.topic,
    summary: String(data.summary || "").slice(0, 120), urgent: data.urgent === true,
    needs_review: false, check: "ok" } };
});
