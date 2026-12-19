// n8n Code node · "Check reply" · Mode: Run Once for All Items   (STARTER: finish the TODOs)
// Checks the LLM's draft. If it is missing, too long or promises things we can't promise,
// use the safe template instead. The email always goes out.
const enquiries = $("Check enquiry").all();
const BANNED = [/guarantee/i /* TODO: add at least 3 more patterns, including one in Malayalam */];
const TEMPLATE = {
  en: (e) => `Hello ${e.name},\n\nThank you for your enquiry about our ${e.course || "courses"}. ` +
    `A counsellor will call you within one working day (9 am to 6 pm).\n\nTecholas Admissions, Kozhikode`,
  ml: (e) => `TODO: write the Malayalam template (ask a Malayalam-speaking classmate to check it)`,
};

return $input.all().map((item, i) => {
  const e = enquiries[i].json;
  const draft = typeof item.json.text === "string" ? item.json.text.trim() : "";
  let reason = null;
  // TODO 1: reason = "llm_failed" when the draft is empty
  // TODO 2: reason = "too_long" when it is over 1200 characters
  // TODO 3: reason = "unsafe_content" when any BANNED pattern matches
  const reply = reason ? TEMPLATE[e.language](e) : draft;
  return { json: { ...e, reply, reply_source: reason ? "template" : "llm", reply_check: reason || "ok" } };
});
