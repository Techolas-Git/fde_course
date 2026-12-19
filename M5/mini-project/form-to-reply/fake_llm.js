// Stand-in for the LLM node in tests: returns a canned draft, or nothing for FORCE_LLM_FAILURE.
// In n8n the real LLM node does this; set its Settings → On Error to "Continue (using error output)".
module.exports = function fakeLlm(e, note = "") {
  if (/FORCE_LLM_FAILURE/.test(note)) return { text: undefined, error: "Request timed out" };
  if (e.id === "T07") return { text: `Hello ${e.name}, thanks for asking! Our AI Engineer course has 100% placement guarantee...` };
  if (e.language === "ml") return { text: `നമസ്കാരം ${e.name}, ${e.course} കോഴ്സിനെക്കുറിച്ച് ചോദിച്ചതിന് നന്ദി. ഒരു പ്രവൃത്തി ദിവസത്തിനുള്ളിൽ കൗൺസിലർ വിളിക്കും. Techolas Admissions, Kozhikode` };
  return { text: `Hello ${e.name}, thank you for asking about ${e.course}. A counsellor will call you within one working day (9 am to 6 pm). Techolas Admissions, Kozhikode` };
};
