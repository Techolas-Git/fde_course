"""F1.12 · Exercise 07 (homework): settings with defaults.

Task: load_settings(path) reads a JSON settings file and returns a dictionary.
  - If the file is missing or broken, return DEFAULTS (and print why).
  - If the file is fine but misses a key, fill that key from DEFAULTS.

Files to try: data/settings.json (good), data/settings_partial.json, data/settings_broken.json, data/nope.json

Example:
    load_settings("data/settings_partial.json")
      -> {'city': 'Kochi', 'currency': 'INR', 'alert_limit': 84.5}

Hints: catch FileNotFoundError and json.JSONDecodeError separately;
       start from a copy: result = dict(DEFAULTS); result.update(loaded)
"""
import json

DEFAULTS = {"city": "Kochi", "currency": "INR", "alert_limit": 84.0}


def load_settings(path):
    pass   # TODO


if __name__ == "__main__":
    for name in ["settings.json", "settings_partial.json", "settings_broken.json", "nope.json"]:
        print(name, "->", load_settings("data/" + name))
