// F2.11 Express exercises: starter. Fill in each TODO, then test with curl.
import express from "express";
import { z } from "zod";

const app = express();
app.use(express.json());

// Exercise N1: add GET /health that returns { "status": "ok", "uptimeSeconds": <number> }
// TODO

// Exercise N2: POST /enquiries validates { name (2+ chars), phone (10 digits), course (one of "FDE", "Data", "Web") }
// Return 201 with the saved enquiry, or 400 with the list of problems.
const Enquiry = z.object({
  // TODO
});

// Exercise N4: rewrite the F2.08 FastAPI route GET /todos/{todo_id} in Express.
// Return 404 { "detail": "Todo not found" } when the id does not exist.
const todos = [
  { id: 1, title: "Finish the to-do PR", done: true },
  { id: 2, title: "Deploy the to-do app", done: false },
];
// TODO

// Exercise N3: add an error-handling middleware that logs the error and returns 500 JSON.
// Test it with this route, which always throws:
app.get("/boom", () => {
  throw new Error("Planned failure for exercise N3");
});
// TODO (error middleware goes LAST)

app.listen(3000, () => console.log("Exercises on http://localhost:3000"));
