#!/usr/bin/env bash
# Prove no secret is in Git: run from the root of your repo.
set -u
echo "1) Is .env ignored?"
git check-ignore -v .env || echo "   WARNING: .env is NOT ignored"
echo "2) Is any .env file tracked?"
git ls-files | grep -E '(^|/)\.env$' && echo "   WARNING: a .env file is committed" || echo "   none tracked"
echo "3) Secret-looking strings in tracked files:"
git grep -n -I -E '(sk-[A-Za-z0-9_-]{16,}|postgres(ql)?://[^:]+:[^@]+@|api[_-]?key\s*=\s*["'"'"'][^"'"'"']{8,})' -- ':!*.example' || echo "   none found"
echo "4) Secret-looking strings anywhere in history:"
git log -p --all | grep -c -E 'sk-[A-Za-z0-9_-]{16,}' || true
