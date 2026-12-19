# Chatbot with memory

One line: what it does and who it is for.

## Run it
```
cp .env.example .env            # add your key and DATABASE_URL
psql "$DATABASE_URL" -f schema.sql
uvicorn app:app --reload        # backend on :8000
npm run dev                     # frontend on :5173
```

## Assumptions
- e.g. "History is trimmed to the newest 1,500 tokens, so very old details can be forgotten."

## Cost
Model used: ______. Average tokens per reply: ______. Average ₹ per reply: ______ (prices checked on ______).

## Evals
Five conversations that test memory. For each: what you said early, what you asked later, did it remember?

| # | Early message | Later question (turn #) | Expected | Got | Pass? |
|---|---------------|-------------------------|----------|-----|-------|
| 1 | "My name is Anjali" | "What's my name?" (turn 3) | Anjali | | |
| 2 | | | | | |
| 3 | | | | | |
| 4 | | | | | |
| 5 | (a long chat: 15+ turns, ask about turn 1) | | | | |

What failed and why (think: trimming!):

## AI use
See AI_USE_LOG.md. Biggest thing I had to fix in the AI's code:
