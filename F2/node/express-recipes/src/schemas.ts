// What a valid recipe looks like. zod checks incoming JSON against this,
// the same job Pydantic does in FastAPI.
import { z } from "zod";

export const NewRecipe = z.object({
  title: z.string().min(3).max(80),
  ingredients: z.array(z.string().min(1)).min(1),
  minutes: z.number().int().positive().max(600),
  vegetarian: z.boolean().default(false),
});

export type NewRecipe = z.infer<typeof NewRecipe>;
export type Recipe = NewRecipe & { id: number };
