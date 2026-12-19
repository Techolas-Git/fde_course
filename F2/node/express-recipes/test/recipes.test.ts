// One test file: start the app on a free port, call it with fetch, check the answers.
import { test, before, after, beforeEach } from "node:test";
import assert from "node:assert/strict";
import type { Server } from "node:http";
import { app } from "../src/app.js";
import { resetStore } from "../src/store.js";

let server: Server;
let base = "";

before(async () => {
  server = app.listen(0);
  await new Promise((r) => server.once("listening", r));
  const addr = server.address();
  if (addr && typeof addr === "object") base = `http://127.0.0.1:${addr.port}`;
});
after(() => server.close());
beforeEach(() => resetStore());

const masalaDosa = { title: "Masala dosa", ingredients: ["dosa batter", "potato", "onion"], minutes: 40, vegetarian: true };

test("POST /recipes adds a recipe and returns 201", async () => {
  const res = await fetch(`${base}/recipes`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(masalaDosa) });
  assert.equal(res.status, 201);
  const body = await res.json();
  assert.equal(body.id, 1);
  assert.equal(body.title, "Masala dosa");
});

test("POST /recipes rejects a bad body with 400", async () => {
  const res = await fetch(`${base}/recipes`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ title: "Te", minutes: -5 }) });
  assert.equal(res.status, 400);
  const body = await res.json();
  assert.equal(body.error, "Invalid recipe");
});

test("DELETE /recipes/:id returns 404 for a missing id", async () => {
  const res = await fetch(`${base}/recipes/99`, { method: "DELETE" });
  assert.equal(res.status, 404);
});
