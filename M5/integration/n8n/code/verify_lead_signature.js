// n8n Code node · "Verify signature" (Run Once for All Items)
// Needs: Webhook node > Options > Raw Body = on; n8n started with NODE_FUNCTION_ALLOW_BUILTIN=crypto
// and the secret in an environment variable (see Setup Guide §5). Never paste the secret into the workflow.
const crypto = require('crypto');
const secret = $env.LEAD_WEBHOOK_SECRET;
const out = [];
for (const item of $input.all()) {
  const h = item.json.headers || {};
  const ts = h['x-lead-timestamp'];
  const sig = h['x-lead-signature'] || '';
  if (!item.binary || !item.binary.data) {
    out.push({ json: { valid: false, reason: 'raw body missing: turn on Webhook > Options > Raw Body' } });
    continue;
  }
  // HMAC must be computed over the EXACT bytes received, not JSON.stringify(body)
  const raw = Buffer.from(item.binary.data.data, 'base64');
  const age = Math.abs(Date.now() / 1000 - Number(ts));
  const expected = 'sha256=' + crypto.createHmac('sha256', secret).update(ts + '.').update(raw).digest('hex');
  const same = sig.length === expected.length && crypto.timingSafeEqual(Buffer.from(sig), Buffer.from(expected));
  const reason = !ts ? 'missing timestamp' : age > 300 ? 'timestamp too old' : !same ? 'signature mismatch' : 'ok';
  out.push({ json: { valid: reason === 'ok', reason, event: reason === 'ok' ? JSON.parse(raw.toString('utf8')) : null } });
}
return out;
