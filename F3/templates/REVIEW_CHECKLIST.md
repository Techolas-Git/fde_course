# Peer review checklist (F3 project PR)

Reviewer: ____________   Author: ____________   PR link: ____________

Tick each box, and leave at least **3 comments on the PR** (one must be a question).
- [ ] I cloned it and the README's "How to run" worked for me, unchanged
- [ ] `python -m pytest -q` passes on my laptop
- [ ] The live link answers `/predict` (I ran `tools/smoke_test.py`)
- [ ] `data/raw/` is untouched (CHECKSUMS match), and cleaning is code, not hand edits
- [ ] The Evals section has a baseline, cross-validated MAE in ₹ and the test MAE
- [ ] The Evals section says where the model fails
- [ ] I can't see leakage (scaling / filling / encoding sit inside the pipeline)
- [ ] The AI use log shows real checking (at least one "Changed" or "Rejected")
- [ ] I picked one function I didn't understand and asked the author to explain it
- [ ] The memo fits on 1 page and recommends at least one action
- [ ] No secrets in the repo (.env, API keys)
