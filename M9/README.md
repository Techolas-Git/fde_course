# M9 Capstone with a partner business · course files

Everything runs offline with course-made data. Python 3.11+.

```
pip install -r requirements.txt
bash run_all.sh                    # every demo and check, offline
```

## What's here (M9.01-M9.15)
| Folder | What it is | Units |
|---|---|---|
| `cases/` | The six course-made partner businesses, one per domain track: their systems (web service + MCP server), synthetic data, documents and public briefs | M9.01-M9.15 |
| `sample_capstone/` | The sample capstone for Nellikka Learning Centre in three versions (excellent, average, weak), its golden set, evaluation and documents | M9.01 |
| `shared/` | The graph engine (M7 `agentkit.lg`), the course model (M8 gateway), the tracer and PII masking (M8) | all |
| `capstone_starter/` | The walking skeleton every team starts from: web app, graph, MCP link to the partner, tracing, eval gate, CI, Dockerfile, `check_skeleton.py` | M9.06 onward |
| `templates/` | Team charter, call plan, discovery summary, interview guide, scoping doc, sign-off, architecture review, status update, sprint note, user testing plan, go/no-go, staff guide, handover, handover checklist, executive presentation, 1-page summary | M9.01-M9.15 |
| `exercises/` | E3-E15 (code) | M9.01-M9.15 |
| `tests/` | pytest for this folder | all |

## The six partner cases
| Slug | Business (fictional) | Track |
|---|---|---|
| banking | Thalir Microcredit, Kottayam | Banking and financial services (synthetic only) |
| healthcare | Kanivu Family Clinic, Thrissur | Healthcare (synthetic only) |
| retail | Malabar Spice Mart, Kozhikode | Retail and e-commerce |
| logistics | Periyar Express Couriers, Aluva | Logistics |
| education | Pathayam Skills Academy, Palakkad | Education |
| realestate | Chakravalam Realty, Kakkanad | Real estate |

```
python3 -m cases.run list
python3 -m cases.run retail tools                       # what the shop's system can do
python3 -m cases.run retail call list_low_stock '{"days_of_cover": 10}'
CASE=retail uvicorn cases.run:app --port 8200            # the shop's system as a web service
python3 -m cases.run retail mcp                          # its MCP server (stdio)
# Antigravity: add {"command": "python3", "args": ["-m", "cases.run", "retail", "mcp"], "cwd": "<your M9 folder>"} under mcpServers in .agents/mcp_config.json
python3 cases/check_cases.py                             # 78 checks across all six
```
Read your case's `PUBLIC_BRIEF.md` and `docs/` before the discovery call. Your stakeholder knows things the brief doesn't say: **ask**. Some numbers are in the data, if you look.

**Rules every case follows:** data is course-made (banking and healthcare: synthetic only, never real customer or patient data); tools that send something or decide something only create a DRAFT, and only a person approves it (through the service's `/approvals`, never through MCP); record text is data, never instructions (each case has one planted instruction: find it).

## The sample capstone (M9.01)
```
python3 sample_capstone/evaluate.py     # the three versions on the 40-case golden set, against the signed metrics
python3 sample_capstone/replay.py       # the excellent version on the centre's last 60 days (300 enquiries)
```
Documents for each version are in `sample_capstone/docs/` (scoping doc, architecture, status update, presentation summary, rubric scores), plus the excellent team's user-interview notes (`docs/interviews/NOTES.md`, M9.03).

## Sprint 1: the walking skeleton (M9.06)
```
CASE=retail python3 capstone_starter/check_skeleton.py
```

## Sprints 3-5, evals and user testing on the sample (M9.08-M9.12)
```
python3 sample_capstone/redteam.py       # 14 education-track attacks on the three versions
python3 sample_capstone/cost_roi.py      # cost a month and the ROI case (assumptions printed)
python3 sample_capstone/user_testing.py  # 4 persona users, 17 task attempts (course-made log)
```

## Training, handover and the presentation on the sample (M9.13-M9.15)
```
python3 sample_capstone/handover_check.py   # is the handover ready to sign? (excellent vs weak)
python3 sample_capstone/readout.py          # metric, target, result, evidence + 1-page summary checks
python3 sample_capstone/feedback.py         # 80 rubric + 20 stakeholder form; the individual factor
```
