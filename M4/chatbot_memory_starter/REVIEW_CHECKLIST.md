# Review checklist for AI-generated code (tick for every diff)

- [ ] I can explain every line in this diff to a classmate.
- [ ] No API key in code, logs or the browser. Keys only in `.env` on the server.
- [ ] No provider SDK called directly in app code: it goes through `LLMClient`.
- [ ] Every model call has a timeout and goes through `with_retries`.
- [ ] SQL uses parameters (`%s`), never f-strings with user text.
- [ ] Errors show the user a clear message; the details go to the log.
- [ ] Tests pass (`pytest -q`) and I added a test for anything new.
- [ ] The diff does only what I asked. Anything extra is removed or explained.
