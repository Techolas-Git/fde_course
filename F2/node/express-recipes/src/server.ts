// Start the server. The port comes from the environment in production.
import { app } from "./app.js";

const PORT = Number(process.env.PORT ?? 3000);
app.listen(PORT, () => {
  console.log(`Saved recipes API on http://localhost:${PORT}`);
});
