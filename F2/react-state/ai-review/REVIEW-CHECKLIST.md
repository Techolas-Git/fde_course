# Reviewing AI-generated code: the checklist (F1.14 checklist + React rules)

Before you accept ANY change from Gemini Code Assist or Antigravity:

1. **Read the diff.** Every line. If you can't explain a line, ask the tool to explain it, or reject it.
2. **Run it.** Click through every feature, including the boring ones. Watch the browser Console for red and yellow messages.
3. **Check the React rules.**
   - Every item in a list has a `key` that stays the same for that item.
   - State changes only through the setter, with a NEW array or object (`[...items, x]`, `items.map(...)`), never `items.push(x)`.
   - `useEffect` has the right dependency array (`[]` = run once).
4. **Check the basics from F1.14.** Clear names, no dead code, no `any`, errors handled, no secrets or hard-coded URLs.
5. **Write review comments.** For each problem: what is wrong, why it matters, what to change.

Never ship code you can't explain.
