"""A small Block Kit checker for the rules people break most (Slack rejects the whole message with invalid_blocks)."""


def validate(blocks):
    errs = []
    if not blocks:
        return ["no blocks"]
    if len(blocks) > 50:
        errs.append("more than 50 blocks")
    ids = set()
    for i, b in enumerate(blocks):
        t = b.get("type")
        if t == "header":
            txt = b.get("text", {})
            if txt.get("type") != "plain_text":
                errs.append(f"block {i}: header text must be plain_text")
            if len(txt.get("text", "")) > 150:
                errs.append(f"block {i}: header longer than 150 characters")
        elif t == "section":
            if not b.get("text") and not b.get("fields"):
                errs.append(f"block {i}: section needs text or fields")
            if len(b.get("fields", [])) > 10:
                errs.append(f"block {i}: more than 10 fields")
            for f in b.get("fields", []) + ([b["text"]] if b.get("text") else []):
                if len(f.get("text", "")) > 2000:
                    errs.append(f"block {i}: text longer than 2000")
        elif t == "actions":
            els = b.get("elements", [])
            if not 1 <= len(els) <= 25:
                errs.append(f"block {i}: actions need 1-25 elements")
            for e in els:
                if e.get("type") == "button":
                    if len(e.get("text", {}).get("text", "")) > 75:
                        errs.append(f"block {i}: button text longer than 75")
                    if e.get("style") not in (None, "primary", "danger"):
                        errs.append(f"block {i}: button style must be primary or danger")
                aid = e.get("action_id")
                if not aid:
                    errs.append(f"block {i}: element without action_id (you cannot tell clicks apart)")
                elif aid in ids:
                    errs.append(f"block {i}: duplicate action_id {aid}")
                ids.add(aid)
        elif t not in ("context", "divider", "image", "input", "rich_text"):
            errs.append(f"block {i}: unknown type {t!r}")
    return errs or ["valid"]
