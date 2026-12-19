// n8n Code node · "Normalise feedback" · Mode: Run Once for All Items
// Turns Google Form column names into short, clean field names.
const out = [];
for (const item of $input.all()) {
  const r = item.json;
  out.push({
    json: {
      received_at: r["Timestamp"] ?? r.timestamp,
      name: String(r["Name"] ?? r.name ?? "").trim(),
      email: String(r["Email"] ?? r.email ?? "")
        .trim().toLowerCase(),
      order_id: String(r["Order ID"] ?? r.order_id ?? "").trim(),
      rating: Number(r["Rating"] ?? r.rating),
      message: String(r["Your feedback"] ?? r.message ?? "")
        .trim(),
    },
  });
}
return out;
