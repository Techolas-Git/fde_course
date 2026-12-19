// n8n Code node · "Check enquiry" · Mode: Run Once for All Items
// Cleans and checks each form submission BEFORE any LLM call or email.
const COURSES = ["Data Analytics", "Full Stack", "AI Engineer"];
const EMAIL = /^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i;

function indianMobile(raw) {
  let d = String(raw || "").replace(/\D/g, "");          // keep digits only
  if (d.length === 12 && d.startsWith("91")) d = d.slice(2);
  if (d.length === 11 && d.startsWith("0")) d = d.slice(1);
  return /^[6-9]\d{9}$/.test(d) ? "+91" + d : null;      // 10 digits, starts 6-9
}

return $input.all().map(({ json: r }) => {
  const problems = [];
  const name = String(r.name || "").trim();
  const email = String(r.email || "").trim().toLowerCase();
  const message = String(r.message || "").trim();
  const phone = indianMobile(r.phone);
  if (!EMAIL.test(email)) problems.push("bad_email");
  if (!phone) problems.push("bad_phone");
  if (!name) problems.push("no_name");
  if (!message) problems.push("empty_message");
  if (!COURSES.includes(r.course)) problems.push("unknown_course");
  const hasMalayalam = /[ഀ-ൿ]/.test(message);  // Malayalam script block
  const language = r.language === "ml" || hasMalayalam ? "ml" : "en";
  return { json: {
    id: r.id, name: name || "there", email, phone, course: r.course, message, language,
    problems, can_email: !problems.includes("bad_email"),
  } };
});
