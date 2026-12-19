// n8n Code node · "Normalise" (Run Once for All Items): form or Telegram event -> one lead shape
function toE164(raw) {
  let d = String(raw || '').replace(/\D/g, '');
  if (d.startsWith('0091')) d = d.slice(4);
  else if (d.length === 12 && d.startsWith('91')) d = d.slice(2);
  else if (d.length === 11 && d.startsWith('0')) d = d.slice(1);
  return d.length === 10 && '6789'.includes(d[0]) ? '+91' + d : null;
}
return $input.all().map(({ json: ev }) => {
  const [first, ...rest] = String(ev.name || '').trim().split(' ');
  const lang = ['en', 'ml'].includes(ev.preferred_language) ? ev.preferred_language
             : /[ഀ-ൿ]/.test(ev.message || '') ? 'ml' : 'en';
  const lead = { event_id: ev.event_id, source: ev.source || 'web_form', firstname: first, lastname: rest.join(' '),
                 email: (ev.email || '').trim().toLowerCase() || null, phone_e164: toE164(ev.phone),
                 course: (ev.course || '').trim(), message: (ev.message || '').trim(), language: lang,
                 consent: Boolean(ev.consent), received_at: ev.received_at };
  lead.problems = [!lead.phone_e164 && 'phone not a valid Indian mobile', !first && 'name missing'].filter(Boolean);
  lead.enquiry_key = lead.phone_e164 ? `${lead.phone_e164}|${lead.course.toLowerCase()}` : null;
  return { json: lead };
});
