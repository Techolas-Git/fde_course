# F2.05 lab: connect the to-do app to a real backend

1. Start the backend: `cd ../backends/todo-backend && ./run.sh` (leave it running).
2. In your to-do app: copy `api.ts` into `src/`, copy `.env.example` to `.env`, restart `npm run dev`.
3. Replace local-only changes with API calls: load the list with `listTodos()` in a `useEffect`, then use `addTodo`, `updateTodo`, `deleteTodo`.
4. Two things are broken on purpose. Open DevTools (F12): **Console** and **Network**.
   - Something stops *every* call. Read the Console message carefully: is it a frontend bug or a backend setting?
   - One action fails with a wrong status code. Click the red row in Network: check the URL, method and status.
5. Write down, for each problem: what you saw, where the fix was (frontend or backend), and what you changed.
