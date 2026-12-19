# Spec: chatbot with memory (M4.04–M4.05 practice mini-project)

Give this spec to Antigravity or Gemini Code Assist ONE STEP AT A TIME. Review every diff before you accept it.
Commit after each step that works. Log every prompt in AI_USE_LOG.md.

## Goal
A web chat that remembers the conversation, streams its replies, stores the history in
PostgreSQL, and shows the token count and ₹ cost of every reply.

## Must reuse
- `../llm/` from M4 (the `LLMClient` interface): no provider SDK calls in your app code.
- `schema.sql` in this folder (tables `conversations` and `messages`).

## Steps (one prompt each)
1. **Database layer** `db.py`: `ChatDB` with `new_conversation()`, `add(cid, role, content, input_tokens, output_tokens, cost_inr)`,
   `history(cid)` (oldest first) and `total_cost(cid)`. psycopg 3, `DATABASE_URL` from the environment, parameterised SQL only.
2. **History trimming** `history.py`: `trim(messages, max_tokens)` keeps the newest messages that fit, never returns an
   empty list, and never starts with an assistant message. Write the tests first (`tests/test_trim.py`).
3. **API** `app.py` (FastAPI): `POST /api/new` → `{conversation_id}`; `POST /api/chat` {conversation_id, message} → NDJSON
   stream of `{"type":"delta","text":...}` then one `{"type":"done","input_tokens","output_tokens","cost_inr"}`.
   Save the user message before calling the model; save the reply with its tokens and ₹ after the stream ends.
   On an `LLMError`, send `{"type":"error","message":...}` and save nothing for that reply.
4. **React chat** (Vite): message list, input, Send, **New chat** button, text appears as it streams,
   "123 tokens · ₹0.0040" under each reply. Reuse `support_assistant/web/streamChat.js`.
5. **README** from `README_TEMPLATE.md`, including the **Evals** section.

## Done means
- streaming chat · history in PostgreSQL · tokens and ₹ per message · a "New chat" button
- tests for the history trimming pass (`pytest -q`)
- README with an Evals section: 5 conversations checked for remembering earlier details
- AI_USE_LOG.md filled in · REVIEW_CHECKLIST.md ticked for every AI-generated change

## Out of scope for this mini-project
Logins, deployment, tools, Malayalam (the booking assistant handles that).
