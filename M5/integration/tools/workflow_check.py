"""Check an exported n8n workflow for structure problems AND the duplicate risks from M5.08.

    python tools/workflow_check.py n8n/*.json exercises/ex13_duplicate_bug.json

Structure: valid JSON, unique node names, connections point at real nodes, every node reachable, Code nodes parse.
Risks (M5.06–M5.10): replying after the work, create-instead-of-upsert, alerts with no "already alerted?" check,
webhooks with no signature check, secrets pasted into the workflow.
"""
import json, re, subprocess, sys, tempfile, os

TRIGGERS = ("webhook", "scheduleTrigger", "manualTrigger")


def check(path):
    w = json.load(open(path, encoding="utf-8"))
    nodes = {n["name"]: n for n in w["nodes"]}
    issues, risks = [], []
    if len(nodes) != len(w["nodes"]):
        issues.append("duplicate node names")
    edges = [(a, c["node"]) for a, v in w["connections"].items() for outs in v["main"] for c in outs]
    for a, b in edges:
        if a not in nodes or b not in nodes:
            issues.append(f"connection {a} -> {b} points at a missing node")
    reach = {n for n in nodes if nodes[n]["type"].split(".")[-1] in TRIGGERS}
    changed = True
    while changed:
        changed = False
        for a, b in edges:
            if a in reach and b not in reach:
                reach.add(b); changed = True
    for n in nodes:
        if n not in reach:
            issues.append(f"node '{n}' is never reached")
    for n in w["nodes"]:
        if n["type"].endswith(".code"):
            with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
                f.write("async function x($input,$json,$,$env){\n" + n["parameters"]["jsCode"] + "\n}")
            r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
            os.unlink(f.name)
            if r.returncode:
                issues.append(f"Code node '{n['name']}' does not parse: {r.stderr.strip().splitlines()[-1]}")
    blob = json.dumps(w)
    # M5 integration risks
    for n in w["nodes"]:
        p = n["parameters"]
        if n["type"].endswith(".webhook"):
            if p.get("responseMode") == "lastNode":
                risks.append(f"'{n['name']}' replies only after the whole workflow: slow runs make the sender retry (duplicates)")
            if "createHmac" not in blob:
                risks.append(f"'{n['name']}' has no signature check: anyone who finds the URL can post fake leads")
        url = str(p.get("url", ""))
        if p.get("method") == "POST" and re.search(r"/crm/v3/objects/(contacts|deals)$", url):
            if "contacts" in url or "enquiry_key" not in json.dumps(p):
                risks.append(f"'{n['name']}' CREATES a record with no unique key: repeats make duplicates (upsert or find-or-create)")
        if "chat.postMessage" in url and "lead_alerts" not in blob:
            risks.append(f"'{n['name']}' posts to Slack with no 'already alerted?' check")
    if re.search(r"(xoxb-|xoxp-|pat-na1-|sk-ant-)[A-Za-z0-9-]{8,}", blob):
        risks.append("a token or key is pasted into the workflow: move it to a credential and rotate it")
    return w["name"], issues, risks


if __name__ == "__main__":
    bad = 0
    for p in sys.argv[1:]:
        name, issues, risks = check(p)
        print(f"{os.path.basename(p)} ({name}): {'OK' if not issues else 'FAIL'} structure, {len(risks)} duplicate/safety risk(s)")
        for i in issues:
            print("  STRUCTURE:", i)
        for r in risks:
            print("  RISK:", r)
        bad += bool(issues)
    sys.exit(1 if bad else 0)
