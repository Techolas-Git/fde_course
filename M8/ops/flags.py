"""Feature flags (M8.17): switch a feature off without a deploy. A flag is a name and on/off, read at request time.

    FLAGS_FILE=ops/flags.json       {"smart_model": false}
    from ops.flags import Flags; flags = Flags(); flags.on("smart_model")

An environment variable FLAG_<NAME>=0 or 1 beats the file (slower to change in Azure: it makes a new revision).
In Azure, keep the file in a mounted volume or use App Configuration (VERIFY); in class, a JSON file is enough.
Every flag has an owner and a date to remove it: old flags are hidden bugs.
"""
import json
import os
from pathlib import Path

DEFAULTS = {"smart_model": False}      # smart_model: send every question to the bigger model (M8.08's hr-smart)


class Flags:
    def __init__(self, path=None):
        self.path = Path(path or os.environ.get("FLAGS_FILE", "ops/flags.json"))

    def all(self):
        try:
            data = {**DEFAULTS, **json.loads(self.path.read_text())}
        except (FileNotFoundError, json.JSONDecodeError):
            data = dict(DEFAULTS)                      # a broken flag file falls back to safe defaults
        for name in list(data):                        # FLAG_SMART_MODEL=0 in the environment beats the file
            env = os.environ.get("FLAG_" + name.upper())
            if env is not None:
                data[name] = env == "1"
        return data

    def on(self, name):
        return bool(self.all().get(name, False))

    def set(self, name, value):
        data = self.all()
        data[name] = bool(value)
        self.path.write_text(json.dumps(data, indent=1))
        return data
