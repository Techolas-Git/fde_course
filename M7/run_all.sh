#!/usr/bin/env bash
# Run every M7 demo in teaching order (M7.01–M7.09, M7.14, M7.10, M7.21, M7.11, M7.15 so far). Run from the M7 folder.
# PostgreSQL is needed for memory/long_term.py and memory/checkpoints.py (set DATABASE_URL, or PGHOST/PGUSER).
set -e
python3 tools/make_job_data.py
python3 tools/make_sheet_data.py
# ---- M7.01 the agent loop ----
python3 agent_loop/from_scratch.py
python3 agent_loop/from_scratch.py --max-steps 2 "Is rooftop solar worth it for a 3-bedroom home in Kochi?"
python3 agent_loop/from_scratch.py "Where is the best biryani in Thalassery?"
python3 agent_loop/guards.py all
python3 agent_loop/guards.py budget
python3 graphs/researcher_graph.py
python3 research_team/team.py
# ---- M7.02 LangGraph-style graphs, state and memory ----
python3 graphs/react_vs_custom.py
python3 memory/short_term.py
python3 memory/long_term.py demo || echo "(PostgreSQL not reachable: set DATABASE_URL)"
python3 memory/checkpoints.py || echo "(PostgreSQL not reachable: set DATABASE_URL)"
# ---- M7.03 the SDKs compared (stand-in unless the SDK and key are present) ----
python3 sdks/compare.py
python3 sdks/compare.py lines
python3 sdks/same_agent_claude.py
python3 sdks/same_agent_openai.py
python3 job_board/api.py demo
# ---- M7.05 multi-agent patterns in LangGraph ----
python3 research_team/patterns.py all
python3 research_team/langgraph_team.py
python3 research_team/langgraph_team.py draw
# ---- M7.06 CrewAI ----
python3 research_team/crewai_team.py
python3 research_team/crewai_team.py hierarchical
python3 research_team/compare_frameworks.py
# ---- M7.07 MCP servers (real MCP SDK) ----
python3 mcp_servers/try_search_server.py
python3 mcp_servers/agent_with_mcp.py
python3 mcp_servers/sheets_server/check_server.py
# ---- M7.08 approval and permissions ----
python3 approval/interrupt_resume.py
python3 approval/approval_queue.py
python3 approval/web_page.py demo
python3 approval/slack_buttons.py
python3 permissions/limits.py
python3 permissions/least_privilege.py
python3 permissions/audit.py
python3 permissions/injection_tests.py
# ---- M7.14 job-hunt agents, sprint 1 (starter: most items TODO) ----
python3 jobhunt/fact_check.py
python3 jobhunt/check_sprint1.py 2>/dev/null
# ---- M7.10 voice agents ----
python3 voice/pipeline.py
python3 voice/pipeline.py budget
python3 voice/turns.py
python3 voice/wer.py
python3 voice/stt_compare.py
python3 voice/consent.py
python3 voice/phone.py
# ---- M7.21 practice: the voice bot (starter: TODO) and the web-search agent ----
python3 voice/server.py demo
python3 practice/voice_bot/my_voice_bot.py --check
python3 practice/web_search_agent/my_search_agent.py --check 2>/dev/null || echo "(web-search agent: starter TODOs)"
# ---- M7.11 reliable agents: limits, timeouts, evals ----
python3 reliability/limits.py
python3 reliability/timeouts.py
python3 reliability/retry.py
python3 reliability/circuit_breaker.py
python3 reliability/reliable_agent.py
python3 agent_evals/trace_view.py
python3 agent_evals/runner.py
python3 agent_evals/runner.py --faulty
python3 agent_evals/judge.py
# ---- M7.15 the mid-build change: its code comes in the change pack, handed out in class ----
# ---- M7.17 the job-hunt eval suite (starter: TODOs and FAILs are expected until your sprint code is done) ----
python3 jobhunt/evals/run_evals.py
# ---- M7.13 (optional) a browser agent on the course job board's page; skipped if Playwright isn't installed ----
python3 -c "import playwright" 2>/dev/null && timeout 60 python3 browser/apply_via_page.py || echo "(M7.13: Playwright not installed: optional)"
# ---- exercises (starter: shows TODO) and tests ----
python3 exercises/m7_01_09_starter.py
python3 exercises/m7_05_08_starter.py
python3 exercises/m7_10_15_starter.py
python3 exercises/m7_13_20_starter.py
python3 -m pytest -q tests
