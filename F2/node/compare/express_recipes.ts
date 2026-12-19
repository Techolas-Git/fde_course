// The same "add a recipe" route in Express + zod.
import express from "express";
import { z } from "zod";

const app = express();
app.use(express.json());
const recipes: object[] = [];

const NewRecipe = z.object({
  title: z.string().min(3).max(80),
  ingredients: z.array(z.string()).min(1),
  minutes: z.number().int().positive().max(600),
  vegetarian: z.boolean().default(false),
});

app.get("/health", (_req, res) => {
  res.json({ status: "ok" });
});

app.post("/recipes", (req, res) => {
  const result = NewRecipe.safeParse(req.body);
  if (!result.success) {
    res.status(400).json({ error: result.error.issues });
    return;
  }
  const recipe = { id: recipes.length + 1, ...result.data };
  recipes.push(recipe);
  res.status(201).json(recipe);
});

app.listen(3000);
