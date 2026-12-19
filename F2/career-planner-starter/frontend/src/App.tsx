import { useState } from "react";
import { getCareerPlan } from "./api";
import type { CareerPlan, CareerRequest } from "./types";
import PlannerForm from "./components/PlannerForm";
import PlanView from "./components/PlanView";

export default function App() {
  const [plan, setPlan] = useState<CareerPlan | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(req: CareerRequest) {
    setLoading(true);
    setError(null);
    try {
      setPlan(await getCareerPlan(req));
    } catch (e) {
      setError(e instanceof Error ? e.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main style={{ maxWidth: 720, margin: "2rem auto", fontFamily: "sans-serif" }}>
      <h1>AI Career Planner</h1>
      <p>A planning aid for freshers. It suggests; you decide.</p>
      <PlannerForm onSubmit={handleSubmit} disabled={loading} />
      {loading && <p>Thinking about your plan…</p>}
      {error && <p role="alert" style={{ color: "crimson" }}>{error}</p>}
      {plan && <PlanView plan={plan} />}
    </main>
  );
}
