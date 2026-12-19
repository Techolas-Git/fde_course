#!/usr/bin/env bash
# F2.07 · undoing a bad AI change with Git. Safe to run: it works in a throwaway folder.
set -e
rm -rf /tmp/undo-demo && mkdir /tmp/undo-demo && cd /tmp/undo-demo
git init -q -b main
git config user.name "Meera" && git config user.email "meera@example.com"
printf 'def add(a, b):\n    return a + b\n' > calc.py
printf 'from calc import add\n\ndef test_add():\n    assert add(2, 3) == 5\n' > test_calc.py
git add . && git commit -qm "add calc with a test"

echo "== 1. The AI tool edits calc.py AND deletes the test (not committed yet) =="
printf 'def add(a, b):\n    return a - b\n' > calc.py
rm test_calc.py
git status --short

echo "== 2. Read the diff before accepting anything =="
git diff --stat

echo "== 3. Throw away ALL uncommitted changes =="
git restore calc.py test_calc.py
git status --short && echo "(clean)"

echo "== 4. A bad change that WAS committed: undo it with a new commit =="
printf 'def add(a, b):\n    return a * b\n' > calc.py
git commit -qam "AI: optimise add"
git log --oneline
git revert --no-edit HEAD
git log --oneline
cat calc.py
