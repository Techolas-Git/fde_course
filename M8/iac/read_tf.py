"""Read a Terraform folder and say, in plain words, what it would create (M8.07). No Terraform needed.
    python3 iac/read_tf.py iac/
    python3 iac/read_tf.py --state iac/state_example.json     # why state is a secret
A reading aid, not a parser: `terraform plan` / `tofu plan` is the real answer (VERIFY on a lab subscription)."""
import json
import re
import sys
from pathlib import Path

PLAIN = {"azurerm_resource_group": "a resource group (a folder for everything below)",
         "azurerm_log_analytics_workspace": "a log store (where container logs go)",
         "azurerm_container_registry": "an image registry",
         "azurerm_container_app_environment": "the apps' private network (Container Apps environment)",
         "azurerm_container_app": "a container app (the running service)"}


def resources(folder):
    out = []
    for f in sorted(Path(folder).glob("*.tf")):
        text = f.read_text()
        for m in re.finditer(r'resource\s+"(\w+)"\s+"(\w+)"\s*{', text):
            out.append((m.group(1), m.group(2), f.name))
    return out


def notes(folder):
    text = "\n".join(p.read_text() for p in Path(folder).glob("*.tf"))
    n = []
    if re.search(r'sensitive\s*=\s*true', text):
        n.append("a sensitive variable: hidden in plan output, but its value is stored in the state file")
    if 'backend "azurerm"' in text:
        n.append("state is kept in an Azure storage account (remote, lockable), not on a laptop or in Git")
    if re.search(r'image\s*=.*:latest', text):
        n.append("WARNING: an image tagged latest")
    if re.search(r'admin_enabled\s*=\s*true', text):
        n.append("WARNING: registry admin password enabled")
    return n


def state_secrets(path):
    found = []

    def walk(x, where):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in ("value", "password", "secret", "key") and isinstance(v, str):
                    found.append((where, k, v[:4] + "…"))
                walk(v, f"{where}.{k}" if where else k)
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk(v, f"{where}[{i}]")
    walk(json.loads(Path(path).read_text()), "")
    return found


if __name__ == "__main__":
    if sys.argv[1:2] == ["--state"]:
        for where, k, v in state_secrets(sys.argv[2]):
            print(f"secret in state: {where} = {v}")
        print("Anyone who can read the state file can read these: lock it down, never commit it.")
    else:
        folder = sys.argv[1] if len(sys.argv) > 1 else "iac"
        rs = resources(folder)
        print(f"{len(rs)} resources would be created:")
        for t, name, f in rs:
            print(f"  + {t + '.' + name:<40} {PLAIN.get(t, t)}")
        for n in notes(folder):
            print("  note:", n)
