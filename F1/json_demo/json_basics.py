# F1.08 · JSON <-> Python
# Run from inside json_demo: python3 json_basics.py
import json

text = '{"name": "Meera", "city": "Kochi", "skills": ["Python", "Linux"], "fresher": true, "phone": null}'

data = json.loads(text)             # loads = load from a String
print(type(data))                   # <class 'dict'>
print(data["skills"][0])            # Python
print(data["fresher"], data["phone"])   # true -> True, null -> None

back = json.dumps(data)             # dumps = dump to a String
print(back)
print(json.dumps(data, indent=2))   # indent makes it readable

with open("profile.json", "w") as f:
    json.dump(data, f, indent=2)    # dump = write to a file

with open("profile.json") as f:
    loaded = json.load(f)           # load = read from a file
print(loaded == data)               # True: nothing was lost
