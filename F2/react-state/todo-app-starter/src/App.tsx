import { useState } from "react";
import type { Todo } from "./types";

// GRADED MINI-PROJECT (frontend part): the to-do app frontend.
// Build it with Gemini Code Assist, ONE small request at a time, and review every change with the checklist.
//
// Must have:
//   1. Add a to-do (a form with a text box; empty titles are not allowed)
//   2. Mark a to-do done / not done (a checkbox)
//   3. Delete a to-do
//   4. Filter: All / Active / Done
//   5. Show how many are left, e.g. "2 left"
// Rules: state changes only through setTodos (never push or change todos directly),
//        every list item has a key, no `any`.

const starter: Todo[] = [
  { id: 1, title: "Buy rice and coconut", done: false },
  { id: 2, title: "Pay KSEB electricity bill", done: true },
];

export default function App() {
  const [todos, setTodos] = useState<Todo[]>(starter);

  return (
    <main>
      <h1>My to-dos</h1>
      {/* TODO: form to add a to-do */}
      {/* TODO: filter buttons */}
      <ul>
        {todos.map((t) => (
          <li key={t.id}>{t.title}</li>
        ))}
      </ul>
      {/* TODO: "N left" counter */}
      <button className="secondary" onClick={() => setTodos([])}>Clear all (remove this button later)</button>
    </main>
  );
}
