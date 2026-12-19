// Mirrors backend/models.py. If you change one, change the other.
export interface CareerRequest {
  education: string;
  skills: string[];
  interests: string[];
  goal: string;
}

export interface Role { title: string; why_it_fits: string }
export interface SkillGap { skill: string; priority: "high" | "medium" | "low" }
export interface RoadmapBlock { weeks: string; focus: string; tasks: string[] }

export interface CareerPlan {
  target_roles: Role[];
  skill_gaps: SkillGap[];
  roadmap: RoadmapBlock[];
  disclaimer: string;
}
