import type { MealPlan } from "./types";

export default function PlanView({ plan }: { plan: MealPlan }) {
  return (
    <section>
      <h2>Your week</h2>
      <div className="grid">
        {plan.days.map((d) => (
          <article className="card" key={d.day}>
            <strong>{d.day}</strong>
            <h3 style={{ margin: "4px 0" }}>{d.recipe.name}</h3>
            <span className={`tag ${d.recipe.diet}`}>{d.recipe.diet}</span>{" "}
            <span className="muted">{d.recipe.minutes} min</span>
            <p className="muted">Uses: {d.uses.length ? d.uses.join(", ") : "nothing you listed"}</p>
          </article>
        ))}
      </div>
      <p className="muted">{plan.note}</p>
    </section>
  );
}
