// src/api.ts in the F2.05 React app.
// BEFORE (works only on your laptop):
//   const API_URL = "http://localhost:8000";
// AFTER: read the backend URL from a build-time variable.
const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export async function getTodos() {
  const res = await fetch(`${API_URL}/todos`);
  if (!res.ok) throw new Error(`Could not load to-dos (${res.status})`);
  return res.json();
}
