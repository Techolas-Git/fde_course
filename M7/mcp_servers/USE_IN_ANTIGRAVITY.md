# Use the course MCP servers from Antigravity

Antigravity (the course's AI coding tool, free with a personal Gmail) is an MCP client, like the agent in
`agent_with_mcp.py`. It reads MCP servers from `mcp_config.json`:

- workspace file: `<the folder you open in Antigravity>/.agents/mcp_config.json` (use this one)
- global file: `~/.gemini/config/mcp_config.json` (all projects)

1. Copy `mcp_config.example.json` to `.agents/mcp_config.json` in the folder you open in Antigravity
   (for example `~/ai-engineer/.agents/mcp_config.json`).
2. Replace `YOUR_NAME` with your Ubuntu user name (run `echo $HOME`). Paths must be absolute.
   The `command` is the Python inside your M7 virtual environment, so the `mcp` package is found.
3. Restart the agent (in `agy`, or the app's MCP Servers settings) and check both servers show as connected.
   Menu names change between versions: if they moved, search the Antigravity MCP docs.
4. Ask: "Using course-search, find pages about solar subsidies." Watch which tool it calls and with what input.

`course-sheets` starts read-only (`SHEETS_READ_ONLY=1`). Remove that line only when you test `append_row`,
and keep the confirmation step: the server, not the AI tool, is what stops an unconfirmed write.

Never put real API keys in `mcp_config.json` inside your repo; it's easy to commit by mistake.
Keep `.agents/` in `.gitignore` if your config holds anything private.
