# Chat with a PDF - <your name>

## What it does
One paragraph: upload a PDF, ask questions, every answer cites its page(s); questions the PDF can't answer get
"I couldn't find that in this document."

## Run it
```
python3 chat_pdf/chat_pdf.py ingest <your.pdf>
python3 chat_pdf/chat_pdf.py ask "..."
python3 chat_pdf/chat_pdf.py eval chat_pdf/eval_questions.json
```

## How it works (in my own words)
Ingestion: parse -> clean -> split -> embed -> store. Query: embed -> search -> answer with citations / refuse.

## Assumptions
- ...

## Evals
| # | Question | Expected page | Result | Score | Pass |
|---|---|---|---|---|---|
| 1 | | | | | |

Passed: x/10. Threshold chosen: ... because ...

## Known limits
- ...
