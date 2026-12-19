# D4 · Write get_place(client, question) that: calls the LLM, validates with your D3 model,
# retries ONCE with a stricter instruction if invalid, then raises a clear error.
# Test it with a fake client (see ../../llm/retry_once.py) for: valid, valid-on-retry, invalid twice.
