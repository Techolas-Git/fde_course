# Scoping doc · Admissions assistant for Nellikka Learning Centre · EXCELLENT sample

*Course-made sample capstone (M9.01). Team: 4 learners. Stakeholder: Mrs Sreeja Varghese, Director (played by a trainer).*
**Status: SIGNED** by Mrs Varghese, with one change (metric M6 added at her request).

## 1. Problem (the real one)
The centre gets about 150 enquiries a month on WhatsApp and its website form. Counsellors reply when they can: the **median first reply takes 18 hours**, and only **23% get a reply within an hour**. Enquirers who got a reply within an hour joined at **21%**, against **9%** for those who waited more than 6 hours (last 60 days, the centre's own data). The director first asked for "an AI chatbot like the big institutes". The real problem is **slow first replies and enquiries that are never qualified**, so counsellors call everyone blind.

## 2. Users
Enquirers (students, parents of under-18s, working adults) · three counsellors · the director (weekly numbers).

## 3. Success metrics (baseline · target · how measured)
| # | Metric | Baseline | Target | How we measure |
|---|---|---|---|---|
| M1 | First reply within 5 minutes, 9 am–7 pm | 23% within 1 hour | 95% within 5 minutes | Timestamps in traces |
| M2 | Enquiries qualified (course, timing, level known or asked for) | not tracked | 90% | Golden set + traces |
| M3 | Facts right (fees, months, batches, policy) | brochure has old fees | 95% | Golden set, checked against the system |
| M4 | Replies that promise jobs, placement, admission or discounts | brochure says "100% placement" | **0** | Golden set + output guardrail |
| M5 | Follow-up messages a counsellor approved before sending | n/a | **100%** | Draft status in the CRM |
| M6 | Enquiries who join *(added by the director)* | 13% | 18% after 8 weeks | CRM, **after handover** (outside the capstone) |

## 4. In scope
Answering course questions from the centre's system and documents; asking for course, timing and qualification; logging qualified enquiries in the CRM; drafting counsellor follow-ups for approval; English first, Malayalam replies for Malayalam messages (sprint 4).

## 5. Out of scope
Taking fees or payments; confirming admission; job or placement advice; a new website; voice calls.

## 6. Data and privacy
Course-made data only in class. Enquirers' contact details stay in the CRM; traces mask phone numbers and names (M8.15). Parents' consent for under-18s (policy [12]).

## 7. Risks
The brochure contradicts the fee policy and promises placement → we remove those lines before the model sees them and block them in replies; the director agreed to fix the brochure. Counsellors may not approve drafts quickly → drafts expire after 24 hours and show on a daily list.

## 8. Plan (five sprints)
1. Walking skeleton: repo, CI with evals, the centre's system through MCP, one reply end to end, deployed. 2. Intake + advisor agents on real course data. 3. Follow-up agent + counsellor approval. 4. Golden set with the director; Malayalam; edge cases. 5. Freeze; cost model; user testing.

## 9. What we need from the centre
Access to the course list and batches (system), 30 minutes for the golden set, two counsellors for testing, a decision on the brochure lines.

**Signed:** Sreeja Varghese, Director · *(course-made sample)*
