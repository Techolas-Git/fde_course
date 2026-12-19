// n8n Code node · "Verify Slack signature" (Run Once for All Items)
// Slack signs: v0=HMAC_SHA256(signing_secret, "v0:" + timestamp + ":" + raw_body)
const crypto = require('crypto');
const secret = $env.SLACK_SIGNING_SECRET;
return $input.all().map((item) => {
  const h = item.json.headers || {};
  const ts = h['x-slack-request-timestamp'];
  const sig = h['x-slack-signature'] || '';
  if (!item.binary || !item.binary.data) return { json: { valid: false, reason: 'raw body missing' } };
  const raw = Buffer.from(item.binary.data.data, 'base64');
  const expected = 'v0=' + crypto.createHmac('sha256', secret).update(`v0:${ts}:`).update(raw).digest('hex');
  const fresh = Math.abs(Date.now() / 1000 - Number(ts)) <= 300;
  const same = sig.length === expected.length && crypto.timingSafeEqual(Buffer.from(sig), Buffer.from(expected));
  if (!fresh || !same) return { json: { valid: false, reason: !fresh ? 'timestamp too old' : 'signature mismatch' } };
  const payload = JSON.parse(new URLSearchParams(raw.toString('utf8')).get('payload'));
  const a = payload.actions[0];
  return { json: { valid: true, action: a.action_id, dealId: a.value, user: payload.user.name,
                   channel: payload.channel.id, ts: payload.message.ts, blocks: payload.message.blocks } };
});
