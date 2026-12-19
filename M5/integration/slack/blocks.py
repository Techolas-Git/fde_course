"""Block Kit for the counsellor's lead alert. Paste the output into Slack's Block Kit Builder to preview it."""

SCORE = {"hot": ":fire: HOT", "warm": ":large_orange_circle: WARM", "cold": ":snowflake: COLD"}
LANG = {"en": "English", "ml": "Malayalam"}


def lead_alert(lead, deal_id, crm_url):
    """lead: firstname, lastname?, course, lead_score, language, reason, phone_e164, source."""
    name = f"{lead['firstname']} {lead.get('lastname') or ''}".strip()
    score = SCORE.get(lead.get("lead_score", "warm"), lead.get("lead_score", "?"))
    fallback = f"New lead: {name} – {lead['course']} ({lead.get('lead_score', '?')})"  # shown in notifications
    blocks = [
        {"type": "header", "text": {"type": "plain_text", "text": f"New enquiry: {name}"}},
        {"type": "section", "fields": [
            {"type": "mrkdwn", "text": f"*Course*\n{lead['course']}"},
            {"type": "mrkdwn", "text": f"*Score*\n{score}"},
            {"type": "mrkdwn", "text": f"*Language*\n{LANG.get(lead.get('language'), lead.get('language'))}"},
            {"type": "mrkdwn", "text": f"*Phone*\n{lead['phone_e164']}"},
        ]},
        {"type": "section", "text": {"type": "mrkdwn", "text": f"*Why:* {lead.get('reason', '–')}"}},
        {"type": "context", "elements": [{"type": "mrkdwn", "text": f"Source: {lead.get('source', 'web_form')} · <{crm_url}|Open in CRM>"}]},
        {"type": "actions", "block_id": "lead_actions", "elements": [
            {"type": "button", "action_id": "call_now", "style": "primary",
             "text": {"type": "plain_text", "text": "Call now"}, "value": str(deal_id)},
            {"type": "button", "action_id": "mark_contacted",
             "text": {"type": "plain_text", "text": "Mark contacted"}, "value": str(deal_id)},
        ]},
    ]
    return fallback, blocks


def after_click(blocks, who, action, when):
    """Replace the buttons with a line saying who did what, so nobody clicks twice."""
    done = {"call_now": f":telephone_receiver: {who} is calling (since {when})",
            "mark_contacted": f":white_check_mark: Marked contacted by {who} at {when}"}[action]
    kept = [b for b in blocks if b.get("type") != "actions"]
    return kept + [{"type": "context", "elements": [{"type": "mrkdwn", "text": done}]}]


def crm_link(portal_id, deal_id):
    return f"https://app.hubspot.com/contacts/{portal_id}/record/0-3/{deal_id}"
