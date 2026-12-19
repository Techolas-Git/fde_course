"""Thin clients for the outside systems (pointing at the mocks by default).

Set BASE_URL, CRM_TOKEN and SLACK_TOKEN in the environment to point at other servers.
Tokens come from the environment, never from the code or Git.
"""
import os
from urllib.parse import quote

from common.http import call

BASE = os.environ.get("BASE_URL", "http://127.0.0.1:8021")


def crm_headers():
    return {"Authorization": "Bearer " + os.environ.get("CRM_TOKEN", "pat-course-valid")}


def crm_search_phone(phone, timeout=3):
    body = {"filterGroups": [{"filters": [{"propertyName": "phone", "operator": "EQ", "value": phone}]}]}
    return call("POST", BASE + "/crm/v3/objects/contacts/search", body, crm_headers(), timeout)


def crm_upsert(phone, props, timeout=3):
    """Create-or-update by phone. Safe to repeat: the same input twice leaves one contact."""
    body = {"inputs": [{"idProperty": "phone", "id": phone, "properties": props}]}
    return call("POST", BASE + "/crm/v3/objects/contacts/batch/upsert", body, crm_headers(), timeout)["results"][0]


def crm_list(after=None, limit=100, timeout=3):
    q = f"?limit={limit}" + (f"&after={after}" if after else "")
    return call("GET", BASE + "/crm/v3/objects/contacts" + q, None, crm_headers(), timeout)


def forms_page(after=None, limit=25, timeout=3):
    # quote() matters: the cursor holds "+05:30", and a bare "+" in a URL arrives as a space
    q = f"?limit={limit}" + (f"&after={quote(after, safe='')}" if after else "")
    return call("GET", BASE + "/forms/submissions" + q, None, None, timeout)


def slack_post(channel, text, timeout=3):
    tok = os.environ.get("SLACK_TOKEN", "xoxb-course-valid")
    r = call("POST", BASE + "/slack/chat.postMessage", {"channel": channel, "text": text}, {"Authorization": "Bearer " + tok}, timeout)
    if not r.get("ok"):
        raise RuntimeError("Slack refused: " + r.get("error", "?"))
    return r


def email_send(to, subject, body, timeout=3):
    return call("POST", BASE + "/email/send", {"to": to, "subject": subject, "body": body}, None, timeout)


def llm_qualify(text, timeout=2):
    return call("POST", BASE + "/llm/qualify", {"text": text}, None, timeout)


def reply_send(to, channel, text, timeout=3):
    return call("POST", BASE + "/reply/send", {"to": to, "channel": channel, "text": text}, None, timeout)


def admin(path, body=None):
    return call("POST" if body is not None else "GET", BASE + "/admin/" + path, body, None, 5)
