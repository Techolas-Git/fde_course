// n8n Code node · "Working hours?" (Run Once for Each Item). Counsellors: 9 AM–6 PM IST, Mon–Sat.
const IST_MS = 5.5 * 3600 * 1000;
const now = new Date($json.now_override || Date.now());
const ist = new Date(now.getTime() + IST_MS);            // shift, then read UTC fields as IST fields
const day = ist.getUTCDay(), mins = ist.getUTCHours() * 60 + ist.getUTCMinutes();
const open = day !== 0 && mins >= 540 && mins < 1080;
let next = null;
if (!open) {
  const d = new Date(Date.UTC(ist.getUTCFullYear(), ist.getUTCMonth(), ist.getUTCDate()));
  if (mins >= 540) d.setUTCDate(d.getUTCDate() + 1);
  while (d.getUTCDay() === 0) d.setUTCDate(d.getUTCDate() + 1);
  next = new Date(d.getTime() + 9 * 3600 * 1000 - IST_MS).toISOString();   // 09:00 IST as UTC
}
return { json: { ...$json, is_open: open, due_at: next,
  alert_key: `${$json.enquiry_key}|${ist.toISOString().slice(0, 10)}` } };
