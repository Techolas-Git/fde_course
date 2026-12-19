import type { Recipe } from "./types";

// Props: the inputs a component receives from its parent.
interface RecipeCardProps {
  recipe: Recipe;
}

export default function RecipeCard({ recipe }: RecipeCardProps) {
  const spice = "🌶".repeat(recipe.spiceLevel ?? 1);
  return (
    <article className="card">
      <h3>{recipe.name}</h3>
      <span className={`tag ${recipe.diet}`}>{recipe.diet}</span>
      <p className="muted">
        {recipe.minutes} min · {spice}
      </p>
      <p>Needs: {recipe.ingredients.join(", ")}</p>
    </article>
  );
}
