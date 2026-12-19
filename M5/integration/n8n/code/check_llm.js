// n8n Code node · "Check LLM output" (Run Once for Each Item). Never trust the model's JSON unchecked.
const COURSES = ['Data Analytics', 'Full-Stack Web', 'Digital Marketing', 'AI Engineering', 'Python Basics'];
const lead = $('Normalise').item.json;
const fallback = (why) => ({ ...lead, course: COURSES.includes(lead.course) ? lead.course : 'unknown', lead_score: 'warm',
  urgency: 'this_week', reason: 'Auto-qualification unavailable; treat as warm and call.', fallback: true, fallback_why: why });
try {
  const text = $json.content?.[0]?.text ?? $json.error?.message ?? '';
  const m = text.match(/\{[\s\S]*\}/);
  if (!m) return { json: fallback('no JSON in reply') };
  const q = JSON.parse(m[0]);
  const ok = (COURSES.includes(q.course) || q.course === 'unknown') && ['hot', 'warm', 'cold'].includes(q.score)
    && ['en', 'ml'].includes(q.language) && ['today', 'this_week', 'later'].includes(q.urgency)
    && typeof q.reason === 'string' && q.reason.length > 0 && q.reason.length <= 140;
  if (!ok) return { json: fallback('failed checks') };
  const course = q.course === 'unknown' && COURSES.includes(lead.course) ? lead.course : q.course;
  return { json: { ...lead, course, lead_score: q.score, urgency: q.urgency, reason: q.reason, fallback: false } };
} catch (e) {
  return { json: fallback('invalid JSON: ' + e.message) };
}
