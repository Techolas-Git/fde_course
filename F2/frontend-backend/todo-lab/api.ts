import type { Todo } from "./types";

// F2.05 lab: copy this file into your to-do app's src/ folder.
// It talks to the ready-made backend. The address comes from .env (VITE_API_URL).
// ⚠ One function here has a bug. Find it with the Network tab, not by reading line by line.
const API_URL = import.meta.env.VITE_API_URL;

async function check(res: Response): Promise<Response> {
  if (!res.ok) {
    throw new Error(`${res.status} ${res.statusText} from ${res.url}`);
  }
  return res;
}

// GET = read
export async function listTodos(): Promise<Todo[]> {
  const res = await check(await fetch(`${API_URL}/todos`));
  return res.json();
}

// POST = create
export async function addTodo(title: string): Promise<Todo> {
  const res = await check(
    await fetch(`${API_URL}/todos`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title }),
    })
  );
  return res.json();
}

// PUT = update (send the whole item)
export async function updateTodo(todo: Todo): Promise<Todo> {
  const res = await check(
    await fetch(`${API_URL}/todos/${todo.id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title: todo.title, done: todo.done }),
    })
  );
  return res.json();
}

// DELETE = delete
export async function deleteTodo(id: number): Promise<void> {
  await check(await fetch(`${API_URL}/todo/${id}`, { method: "DELETE" }));
}
