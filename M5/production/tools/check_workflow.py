"""Review an exported n8n workflow for the M5 "production-ready" rules.

    python3 tools/check_workflow.py n8n/workflows/*.json

Checks (each prints PASS / FAIL / WARN):
  1. connections only point at nodes that exist
  2. an error workflow is set (settings.errorWorkflow), unless this IS the error workflow
  3. every node that calls another system (HTTP Request, Slack, CRM nodes) has Retry On Fail, max 5 tries
  4. every HTTP Request node has a timeout
  5. no test webhook URLs (/webhook-test/) left in the workflow
  6. no secrets typed into the workflow (tokens belong in n8n credentials)
"""
import json
import re
import sys

CALLERS = ("httpRequest", "slack", "hubspot", "salesforce", "telegram", "gmail")
SECRET = re.compile(r"(Bearer\s+[A-Za-z0-9._-]{8,}|xox[bp]-[A-Za-z0-9-]{8,}|pat-[a-z0-9-]{8,}|sk-[A-Za-z0-9]{16,})")


def check(path):
    w = json.load(open(path))
    names = {n["name"] for n in w["nodes"]}
    res = []
    bad = [f"{a} -> {t['node']}" for a, c in w.get("connections", {}).items() for out in c.get("main", []) for t in out
           if t["node"] not in names or a not in names]
    res.append(("FAIL" if bad else "PASS", "connections point at real nodes" + (": " + ", ".join(bad) if bad else "")))
    is_error_wf = any(n["type"].endswith("errorTrigger") for n in w["nodes"])
    ew = w.get("settings", {}).get("errorWorkflow")
    if is_error_wf:
        res.append(("PASS", "this is an error workflow (starts with Error Trigger)"))
    elif not ew:
        res.append(("FAIL", "no error workflow set (Workflow settings > Error workflow)"))
    elif "REPLACE" in ew:
        res.append(("WARN", "error workflow is a placeholder: set it to your error workflow's ID after import"))
    else:
        res.append(("PASS", f"error workflow set ({ew})"))
    for n in w["nodes"]:
        if any(n["type"].endswith(c) or c in n["type"].lower() for c in CALLERS):
            if not n.get("retryOnFail"):
                res.append(("FAIL", f'"{n["name"]}" calls another system but has no Retry On Fail'))
            elif n.get("maxTries", 3) > 5:
                res.append(("FAIL", f'"{n["name"]}" retries {n["maxTries"]} times (max 5: then let the error workflow handle it)'))
            else:
                res.append(("PASS", f'"{n["name"]}" retries: {n.get("maxTries", 3)} tries, {n.get("waitBetweenTries", 1000)} ms apart'))
        if n["type"].endswith("httpRequest") and not n["parameters"].get("options", {}).get("timeout"):
            res.append(("FAIL", f'"{n["name"]}" has no timeout'))
    text = json.dumps(w)
    res.append(("FAIL" if "/webhook-test/" in text else "PASS", "no test webhook URLs"))
    found = SECRET.findall(text)
    res.append(("FAIL" if found else "PASS", "no secrets in the workflow" + (": " + found[0][:12] + "..." if found else "")))
    return w["name"], res


def main():
    failed = 0
    for p in sys.argv[1:]:
        name, res = check(p)
        print(f"{name}  ({p.split('/')[-1]})")
        for status, msg in res:
            print(f"  {status:4}  {msg}")
            failed += status == "FAIL"
    print(f"\n{failed} FAIL")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
