// Run with: npx tsx src/validate-demo.ts   (no server needed)
import { NewRecipe } from "./schemas.js";

const good = { title: "Puttu and kadala", ingredients: ["rice flour", "black chana"], minutes: 35 };
const bad = { title: "Te", ingredients: [], minutes: -5 };

const ok = NewRecipe.safeParse(good);
console.log("good ->", ok.success, ok.success ? ok.data : "");

const notOk = NewRecipe.safeParse(bad);
console.log("bad  ->", notOk.success);
if (!notOk.success) {
  for (const issue of notOk.error.issues) {
    console.log(`  ${issue.path.join(".")}: ${issue.message}`);
  }
}
