import { useState } from "react";
import type { CareerRequest } from "../types";

interface Props { onSubmit: (req: CareerRequest) => void; disabled: boolean }

const toList = (s: string) => s.split(",").map(x => x.trim()).filter(Boolean);

export default function PlannerForm({ onSubmit, disabled }: Props) {
  const [education, setEducation] = useState("");
  const [skills, setSkills] = useState("");
  const [interests, setInterests] = useState("");
  const [goal, setGoal] = useState("");

  return (
    <form onSubmit={e => {
      e.preventDefault();
      onSubmit({ education, skills: toList(skills), interests: toList(interests), goal });
    }}>
      <label>Education <input value={education} onChange={e => setEducation(e.target.value)} /></label>
      <label>Skills (comma separated) <input value={skills} onChange={e => setSkills(e.target.value)} /></label>
      <label>Interests (comma separated) <input value={interests} onChange={e => setInterests(e.target.value)} /></label>
      <label>Goal <textarea value={goal} onChange={e => setGoal(e.target.value)} /></label>
      <button type="submit" disabled={disabled}>Make my plan</button>
    </form>
  );
}
