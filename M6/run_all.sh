#!/usr/bin/env bash
# Re-make the course documents and run every M6.01–M6.15 demo in order. Run from the M6 folder.
set -e
python3 tools/make_course_docs.py
python3 tools/faq_data.py
python3 embeddings/embed_faq.py
python3 embeddings/multilingual_test.py
python3 embeddings/cost_calc.py
python3 vectordb/vector_index.py
rm -rf models hr_demo/hr.db
python3 hr_demo/hr_assistant.py ingest
python3 vectordb/qdrant/qdrant_demo.py
python3 vectordb/pg/arrays_demo.py || echo "(PostgreSQL not reachable: set PGHOST/PGPORT/PGUSER)"
python3 parsing/parse_demo.py all
python3 parsing/web_demo.py
python3 ocr/ocr_forms.py
python3 ocr/vision_compare.py
python3 pipeline/rerun_demo.py
python3 hr_demo/hr_assistant.py demo
# ---- M6.06-M6.10: better retrieval, permissions, rewriting, citations, agentic retrieval ----
python3 tools/make_hr_corpus.py
rm -f models/course_embedder_m6b.pkl
python3 retrieval/chunking_demo.py
python3 retrieval/chunking_demo.py show
python3 retrieval/filters_demo.py versions
python3 retrieval/filters_demo.py when
python3 retrieval/filters_demo.py extract
python3 retrieval/hybrid_demo.py
python3 retrieval/hybrid_demo.py rrf
python3 retrieval/hybrid_demo.py codes
python3 retrieval/rerank_demo.py
python3 retrieval/rerank_demo.py one
python3 retrieval/rerank_demo.py cost
python3 retrieval/permissions_demo.py who
python3 retrieval/permissions_demo.py leak
(python3 retrieval/pg/pg_demo.py load && python3 retrieval/pg/pg_demo.py fts && python3 retrieval/pg/pg_demo.py rls) || echo "(PostgreSQL not reachable: set PGHOST/PGPORT/PGUSER/PGDATABASE)"
python3 agentic/rewrite_demo.py followups
python3 agentic/rewrite_demo.py manglish
python3 agentic/rewrite_demo.py show
python3 agentic/citations_demo.py answers
python3 agentic/citations_demo.py check
python3 agentic/citations_demo.py weak
python3 agentic/agent_demo.py
python3 agentic/agent_demo.py runaway
python3 agentic/agent_demo.py maths
python3 hr_demo/hr_assistant_v2.py demo
# ---- M6.11-M6.15: design doc, evaluation, golden dataset, city guide sprint 1, change + handover ----
python3 tools/make_travel_corpus.py
rm -f models/course_embedder_travel.pkl eval/runs/*.json
python3 city_guide/measure_choices.py
python3 city_guide/cost_month.py
python3 city_guide/doc_check.py design data/deliverables/design_doc_weak.md
python3 city_guide/doc_check.py design data/deliverables/design_doc_strong.md
python3 eval/run_eval.py hr-pipeline --failures
python3 eval/run_eval.py hr-agent
python3 eval/compare.py eval/runs/hr-pipeline.json eval/runs/hr-agent.json
python3 eval/report.py eval/runs/hr-agent.json --baseline eval/runs/hr-pipeline.json --out hr_demo/EVAL_REPORT.md
python3 eval/judge_check.py
python3 eval/frameworks.py export eval/runs/hr-agent.json
python3 eval/frameworks.py deepeval eval/runs/hr-agent.json
python3 eval/coverage.py data/travel_eval/golden_kochi_draft.json
python3 eval/coverage.py data/travel_eval/golden_kochi_v1.json
python3 city_guide/scoreboard.py --guide my_guide
python3 city_guide/impact_estimate.py
python3 city_guide/doc_check.py handover data/deliverables/handover_doc_weak.md
python3 city_guide/doc_check.py handover data/deliverables/handover_doc_strong.md
# ---- M6.16-M6.20: one-day plans, evaluation report, practice, shipping ----
python3 city_guide/plan_scoreboard.py --planner my_planner --failures
python3 city_guide/checkpoint.py --guide my_guide --planner my_planner
python3 city_guide/doc_check.py changelog data/deliverables/design_doc_v1_1.md
python3 city_guide/fix_loop.py --guide my_guide
python3 practice/search_compare.py --each
python3 practice/repo_chat.py measure
python3 practice/repo_chat.py ask "Where is history_file used?"
python3 city_guide/preflight.py data/deliverables/ship_sample
python3 city_guide/doc_check.py handover data/deliverables/handover_doc_final.md
python3 -m pytest -q tests
