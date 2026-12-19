# Architecture · Nellikka admissions assistant · EXCELLENT sample

```
WhatsApp / website form
        |
   FastAPI app (Container Apps, Easy Auth for staff pages)            M8.02, M8.05
        |
   LangGraph-style graph (agentkit.lg)                                M7.05
     intake (rules) -> advisor -> log -> followup --interrupt--> counsellor approves
        |               |                    |
        |               |                    +-- draft_followup (MCP tool, pending_approval)
        |               +-- course_info / list_courses (MCP tools: the centre's system = facts)
        |               +-- policy lines -> LiteLLM gateway -> model, with citations   M8.08
        |               +-- guardrails: clean docs before, check reply after          M8.14
        +-- log_enquiry (MCP tool) only when course, timing and level are known
   Tracing (Langfuse / course tracer), PII masked; cost per enquiry in Rs            M8.12, M8.15
   CI: 40-case golden set gates every PR on M2-M5                                    M8.11
```

**Key decisions**
- *Rules first for intake* (course, timing, level): free, instant, testable. The model only answers policy questions.
- *Facts from the system, never from the model* (fees, batches, seats): the brochure is out of date.
- *Promise guardrail before AND after* the model: documents are cleaned, replies are checked, and the signed policy line [11] replaces any promise.
- *A person sends every follow-up*: the graph pauses at `interrupt()` until a counsellor approves.

**Cost:** the 60-day replay cost Rs 0.11 in model calls at course-model token counts (`replay.py`); hosting and tracing within the free tiers checked in M8 (VERIFY prices before quoting).
