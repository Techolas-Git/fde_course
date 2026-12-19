import { useEffect, useState } from "react";
import PlannerForm from "./PlannerForm";
import PlanView from "./PlanView";
import { getPlan, getRecipes } from "./api";
import type { MealPlan, PlanRequest } from "./types";

export default function App() {
  const [recipeCount, setRecipeCount] = useState<number | null>(null);
  const [plan, setPlan] = useState<MealPlan | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  // useEffect with [] runs ONCE, after the first render: load data on start
  useEffect(() => {
    getRecipes()
      .then((recipes) => setRecipeCount(recipes.length))
      .catch((err: Error) => setError(err.message));
  }, []);

  async function handlePlan(request: PlanRequest) {
    setBusy(true);
    setError("");
    try {
      setPlan(await getPlan(request));
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <main>
      <h1>AI recipe planner</h1>
      <p className="muted">{recipeCount === null ? "Loading recipes…" : `${recipeCount} recipes available`}</p>
      <PlannerForm onSubmit={handlePlan} busy={busy} />
      {error && <p className="error">⚠ {error}</p>}
      {plan && <PlanView plan={plan} />}
    </main>
  );
}
