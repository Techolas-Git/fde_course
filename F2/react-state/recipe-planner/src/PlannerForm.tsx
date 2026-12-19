import { useState, type FormEvent } from "react";
import type { Diet, PlanRequest } from "./types";

interface PlannerFormProps {
  onSubmit: (request: PlanRequest) => void;
  busy: boolean;
}

export default function PlannerForm({ onSubmit, busy }: PlannerFormProps) {
  // Controlled inputs: React state holds what is in each box
  const [ingredients, setIngredients] = useState("coconut, onion, tomato");
  const [diet, setDiet] = useState<Diet | "any">("veg");

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); // stop the browser reloading the page
    const list = ingredients
      .split(",")
      .map((s) => s.trim())
      .filter((s) => s !== "");
    onSubmit({ ingredients: list, diet });
  }

  return (
    <form className="card" onSubmit={handleSubmit}>
      <label htmlFor="ingredients">Ingredients you have (comma separated)</label>
      <input
        id="ingredients"
        value={ingredients}
        onChange={(e) => setIngredients(e.target.value)}
        style={{ width: "100%", margin: "6px 0 12px" }}
      />
      <label htmlFor="diet">Diet </label>
      <select id="diet" value={diet} onChange={(e) => setDiet(e.target.value as Diet | "any")}>
        <option value="any">Any</option>
        <option value="veg">Vegetarian</option>
        <option value="vegan">Vegan</option>
        <option value="non-veg">Non-vegetarian</option>
      </select>{" "}
      <button type="submit" disabled={busy}>
        {busy ? "Planning…" : "Plan my week"}
      </button>
    </form>
  );
}
