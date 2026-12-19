# Exercise T4 · Rewrite 3 badly designed tools

Each tool below "works", but a model will misuse it. For each one, write a better definition
(name, description, input schema) and say in one line what goes wrong with the original.
Rules from class: one job per tool · a name that is a verb_noun · a description that says WHEN to use it
and WHAT it returns · strict inputs (types, enums, patterns, required) · read-only unless it must change data ·
anything that changes data needs a confirmation step.

## Bad tool 1
```json
{"name": "data",
 "description": "Gets data.",
 "input_schema": {"type": "object", "properties": {"q": {"type": "string"}}}}
```

## Bad tool 2
```json
{"name": "manage_order",
 "description": "Look up, cancel, refund or change the address of an order.",
 "input_schema": {"type": "object",
   "properties": {"action": {"type": "string"}, "order": {"type": "string"},
                  "amount": {"type": "number"}, "address": {"type": "string"}}}}
```

## Bad tool 3
```json
{"name": "run_query",
 "description": "Runs any SQL on the shop database and returns everything.",
 "input_schema": {"type": "object", "properties": {"sql": {"type": "string"}}}}
```
