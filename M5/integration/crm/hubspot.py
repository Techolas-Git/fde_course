"""A small HubSpot CRM client with httpx: auth, create, search, update, upsert, pagination, retries.

Auth: a HubSpot **service key** (Development > Keys > Service keys), sent as a Bearer token.
(Service keys replaced "private app" tokens for new integrations in 2026.)
"""
import os, time, json
import httpx


class HubSpotError(Exception):
    def __init__(self, status, body):
        self.status, self.body = status, body
        msg = body.get("message") if isinstance(body, dict) else str(body)
        super().__init__(f"HubSpot {status}: {msg}")


class HubSpot:
    def __init__(self, token=None, base=None, max_retries=5, verbose=True):
        self.token = token or os.environ.get("HUBSPOT_TOKEN")
        if not self.token:
            raise SystemExit("Missing HUBSPOT_TOKEN (your service key). Add it to .env.")
        self.base = (base or os.environ.get("HUBSPOT_BASE", "https://api.hubapi.com")).rstrip("/")
        self.c = httpx.Client(base_url=self.base, timeout=15.0,
                              headers={"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"})
        self.max_retries, self.verbose, self.calls = max_retries, verbose, 0

    # ── one place for every request: retries on 429 and 5xx with backoff ──
    def _call(self, method, path, **kw):
        for attempt in range(self.max_retries + 1):
            self.calls += 1
            r = self.c.request(method, path, **kw)
            if r.status_code == 429 or r.status_code >= 500:
                wait = float(r.headers.get("Retry-After") or 0) or min(8.0, 0.5 * 2 ** attempt)
                if self.verbose:
                    print(f"    {r.status_code} on {method} {path.split('?')[0]} -> wait {wait:.1f}s, retry {attempt + 1}")
                time.sleep(wait)
                continue
            body = r.json() if r.content else {}
            if r.status_code >= 400:
                raise HubSpotError(r.status_code, body)
            return body
        raise HubSpotError(429, {"message": f"gave up after {self.max_retries} retries"})

    # ── properties ──
    def create_property(self, obj, name, label, ptype="string", field="text", unique=False, options=None):
        body = {"name": name, "label": label, "type": ptype, "fieldType": field,
                "groupName": "contactinformation" if obj == "contacts" else "dealinformation", "hasUniqueValue": unique}
        if options:
            body["options"] = [{"label": o, "value": o.lower()} for o in options]
        try:
            self._call("POST", f"/crm/v3/properties/{obj}", json=body)
            return "created"
        except HubSpotError as e:
            if e.status == 409:
                return "already exists"
            raise

    # ── records ──
    def create(self, obj, props):
        return self._call("POST", f"/crm/v3/objects/{obj}", json={"properties": props})

    def get(self, obj, rid, props=None):
        q = {"properties": ",".join(props)} if props else None
        return self._call("GET", f"/crm/v3/objects/{obj}/{rid}", params=q)

    def update(self, obj, rid, props):
        return self._call("PATCH", f"/crm/v3/objects/{obj}/{rid}", json={"properties": props})

    def search(self, obj, prop, value, props=None, limit=10):
        body = {"filterGroups": [{"filters": [{"propertyName": prop, "operator": "EQ", "value": value}]}], "limit": limit}
        if props:
            body["properties"] = props
        return self._call("POST", f"/crm/v3/objects/{obj}/search", json=body)["results"]

    def upsert(self, obj, id_property, records):
        """Create-or-update in one call, matched on a UNIQUE property (e.g. email or phone_e164)."""
        inputs = [{"idProperty": id_property, "id": r[id_property], "properties": r} for r in records]
        return self._call("POST", f"/crm/v3/objects/{obj}/batch/upsert", json={"inputs": inputs})["results"]

    def list_all(self, obj, props=None, page_size=100):
        """Yield every record, following paging.next.after until there is no next page."""
        after = None
        while True:
            q = {"limit": page_size}
            if props:
                q["properties"] = ",".join(props)
            if after:
                q["after"] = after
            page = self._call("GET", f"/crm/v3/objects/{obj}", params=q)
            yield from page["results"]
            after = page.get("paging", {}).get("next", {}).get("after")
            if not after:
                return

    def associate_deal_contact(self, deal_id, contact_id):
        return self._call("PUT", f"/crm/v4/objects/deals/{deal_id}/associations/default/contacts/{contact_id}")

    def deal_stages(self):
        res = self._call("GET", "/crm/v3/pipelines/deals")["results"][0]
        return {s["label"]: s["id"] for s in res["stages"]}


def pretty(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2)
