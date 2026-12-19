import type { CareerPlan } from "../types";

// TODO (F2.10): show roles, skill gaps (with priority) and the roadmap blocks nicely.
export default function PlanView({ plan }: { plan: CareerPlan }) {
  return (
    <section>
      <h2>Suggested roles</h2>
      <ul>{plan.target_roles.map(r => <li key={r.title}>{r.title}</li>)}</ul>
      <p><small>{plan.disclaimer}</small></p>
    </section>
  );
}
