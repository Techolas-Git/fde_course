// The Express app: middleware first, then routes, then the error handler.
import express, { type NextFunction, type Request, type Response } from "express";
import { NewRecipe } from "./schemas.js";
import { addRecipe, deleteRecipe, listRecipes } from "./store.js";

export const app = express();

// Middleware 1: turn a JSON body into req.body
app.use(express.json());

// Middleware 2: log every request (method, path, status, time taken)
app.use((req: Request, res: Response, next: NextFunction) => {
  const start = Date.now();
  res.on("finish", () => {
    console.log(`${req.method} ${req.path} -> ${res.statusCode} (${Date.now() - start} ms)`);
  });
  next();
});

app.get("/health", (_req, res) => {
  res.json({ status: "ok" });
});

app.get("/recipes", (_req, res) => {
  res.json(listRecipes());
});

app.post("/recipes", (req, res) => {
  const result = NewRecipe.safeParse(req.body);
  if (!result.success) {
    res.status(400).json({
      error: "Invalid recipe",
      details: result.error.issues.map((i) => ({ field: i.path.join("."), message: i.message })),
    });
    return;
  }
  res.status(201).json(addRecipe(result.data));
});

app.delete("/recipes/:id", (req, res) => {
  const id = Number(req.params.id);
  if (!deleteRecipe(id)) {
    res.status(404).json({ error: `No recipe with id ${id}` });
    return;
  }
  res.status(204).end();
});

// Any other path: 404 as JSON
app.use((req, res) => {
  res.status(404).json({ error: `Not found: ${req.method} ${req.path}` });
});

// Error handler: 4 parameters tell Express this is the error middleware
app.use((err: Error, _req: Request, res: Response, _next: NextFunction) => {
  console.error("Unexpected error:", err.message);
  res.status(500).json({ error: "Something went wrong on our side" });
});
