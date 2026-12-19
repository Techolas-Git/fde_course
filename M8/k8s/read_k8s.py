"""Say in plain words what a folder of Kubernetes manifests would run (M8.07). Needs only PyYAML.
    python3 k8s/read_k8s.py k8s/"""
import sys
from pathlib import Path

import yaml


def describe(doc):
    k, name, spec = doc["kind"], doc["metadata"]["name"], doc.get("spec", {})
    if k == "Deployment":
        c = spec["template"]["spec"]["containers"][0]
        secrets = [e["name"] for e in c.get("env", []) if "valueFrom" in e]
        probes = [p for p in ("readinessProbe", "livenessProbe") if p in c]
        tag = c["image"].rsplit(":", 1)[-1]
        lines = [f"Deployment {name}: keep {spec['replicas']} copies of {c['image']} running",
                 f"  limits {c['resources']['limits']}, probes: {', '.join(probes) or 'NONE'}",
                 f"  env from Secrets: {', '.join(secrets) or 'none'}"]
        if tag == "latest" or ":" not in c["image"]:
            lines.append("  WARNING: no version tag")
        return lines
    if k == "Service":
        return [f"Service {name} ({spec.get('type', 'ClusterIP')}): port {spec['ports'][0]['port']} -> pods' "
                f"{spec['ports'][0]['targetPort']}" + (" (cluster only)" if spec.get("type", "ClusterIP") == "ClusterIP" else "")]
    if k == "HorizontalPodAutoscaler":
        m = spec["metrics"][0]["resource"]
        return [f"Autoscaler {name}: {spec['minReplicas']}-{spec['maxReplicas']} pods, add pods above "
                f"{m['target']['averageUtilization']}% {m['name']}"]
    return [f"{k} {name}"]


if __name__ == "__main__":
    for f in sorted(Path(sys.argv[1] if len(sys.argv) > 1 else "k8s").glob("*.yaml")):
        for doc in yaml.safe_load_all(f.read_text()):
            for line in describe(doc):
                print(line)
