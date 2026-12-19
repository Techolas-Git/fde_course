# Golden dataset: template, coverage checklist, expert-change record

## The file (golden_<city>_v1.json)
```json
{"meta": {"name": "[city] city guide golden dataset", "version": "0.1", "size": 0,
          "signed_off_by": "not yet (draft)", "change_log": ["0.1 drafted by the team"], "change_record": []},
 "items": [
  {"id": "K01", "type": "easy", "q": "[the question as a traveller types it]",
   "expected": "[what the expert would say, short]", "must_include": ["[fact]", "[number]"],
   "sources": [{"doc": "[file.md]", "section": 1}], "notes": "[why this question is here]"},
  {"id": "K02", "type": "unanswerable", "q": "[a question to refuse]", "expected": "Refuse politely.",
   "must_include": [], "sources": [], "notes": "[why it must be refused]"}
 ]}
```
Types: easy, hard, multi_step, manglish, hindi (or your users' languages), unanswerable, tricky.

## Coverage checklist (run python3 eval/coverage.py <file>)
- [ ] 40-60 questions
- [ ] every type present, roughly: easy 25%, hard 20%, multi-step 10%, other languages 10%, unanswerable 10%, tricky 8%
- [ ] the questions users really ask every day (from the client's team) are in
- [ ] every answerable question has an expected answer, must_include facts and a source
- [ ] at least 4 unanswerable questions (out of scope, not in the sources, not allowed)
- [ ] no duplicates (the same question for a different user is fine)
- [ ] signed off by the expert; version and change log updated; committed to Git

## Expert-change record (fill it in during the session)
| id | change (corrected / added / removed / settled) | old expected answer | new expected answer | why it mattered |
|---|---|---|---|---|
