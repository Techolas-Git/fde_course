# Frontend ↔ backend exercises

Start the ready-made to-do backend first: `cd ../../frontend-backend/backends/todo-backend && ./run.sh`

1. `fb1-get.mjs`: call GET /todos and print each to-do as `[x] title` or `[ ] title`. Run with `node fb1-get.mjs`.
2. `fb2-post.mjs`: POST a new to-do, print the status code and the item the server sent back, then GET the list again.
3. In your React to-do app, open DevTools → Network. Make a call fail on purpose (e.g. stop the backend, or delete an id that doesn't exist). Write 3–4 sentences: the request URL, method, status code, and what it tells you.

Tip: Node is not a browser, so CORS never blocks these scripts. That is why "it works in Node but not in my React app" usually means CORS.
