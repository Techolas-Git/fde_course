import RecipeCard from "./RecipeCard";
import { recipes } from "./data";

// App is the parent. It passes one recipe to each RecipeCard through props.
export default function App() {
  return (
    <main>
      <h1>Recipe planner</h1>
      <p className="muted">F2.03: cards from typed mock data</p>
      <div className="grid">
        <RecipeCard recipe={recipes[0]} />
        <RecipeCard recipe={recipes[1]} />
        <RecipeCard recipe={recipes[2]} />
      </div>
    </main>
  );
}
