import type { CareerPlan, CareerRequest } from "./types";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

export async function getCareerPlan(req: CareerRequest): Promise<CareerPlan> {
  const res = await fetch(`${API_URL}/career-plan`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(req),
  });
  if (!res.ok) {
    // TODO (F2.10): turn 422 and 502 into friendly messages for the user
    throw new Error(`Request failed: ${res.status}`);
  }
  return res.json();
}
