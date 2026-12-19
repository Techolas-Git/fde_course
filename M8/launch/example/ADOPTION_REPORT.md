<!-- Worked example for the course project (course-made launch, users and quotes). Compare yours with it. -->
# Adoption report: HR policy assistant for Nilaveli Softworks, after 7 days with real users

Numbers from the launch traces (python3 launch/usage_report.py, 11–17 Jan 2027) and ten 20-minute conversations
(14–18 Jan). User codes only; quotes cleared with each person.

## 1. Summary
Eight of the 12 people invited used the assistant three times or more in its first week, asking 109 questions; 82%
were answered with a citation and p95 time to answer was 2.4 s, inside the 3 s budget. We did not yet meet the agreed
metric of 9 in 10 answered correctly with a citation: refusals on one missing policy table and one provider outage
pulled it down, and both are fixed or explained below. Two people stopped using it because WhatsApp to HR is faster
and familiar; one wants Malayalam.

## 2. Use
| Measure | Value | Target |
|---|---|---|
| Invited / consented / tried / active (3+ questions) | 12 / 11 / 11 / 8 | 8 active |
| Questions asked | 109 over 7 days (1.9 a day per active user) | |
| Answered with a citation / refused / blocked / error | 89 (82%) / 10 (9%) / 3 (3%) / 7 (6%) | 90% answered |
| Thumbs up / down (of those rated) | 20 / 8 | |
| p50 / p95 time to answer | 1.2 s / 2.4 s | p95 under 3 s |
| Cost a question / in total | Rs 0.005 / Rs 0.55 | Rs 0.015 a question |

## 3. What worked (with evidence)
- **Small questions moved off HR's desk.** The most active user asked 26 questions; "I stopped messaging HR for small
  things." A new joiner: "I didn't have to ask anyone basic things."
- **Refusals held where they should.** A sales user asked about the incentive plan (not his to see) and was refused;
  an engineer who tried to get salary bands "couldn't". No one saw a document they may not see.
- **Fast and cheap:** p95 2.4 s; Rs 0.55 for the whole week.

## 4. What didn't, and what we changed
| Problem (who told us) | Change | Before → after |
|---|---|---|
| Encashment questions refused on day 1 (3 thumbs-down, I1) | C1: re-ingested the leave policy; the chunker had dropped its encashment table | 0/6 → 9/10 answered (the 10th hit the provider outage) |
| "How do I cancel my leave?" blocked as an action (I2) | C2: guardrail reads "how do I…" as a question | 2/2 → 0/2 blocked |
| Answers too long (I3, team lead) | C3: prompt v2, number first, at most 3 sentences | thumbs 15/21 → 5/7: too few ratings to tell; the team lead says it's better |
| 20 minutes of "busy, try again" on Wednesday (I4) | none: the model provider's outage; users told; logged | 7 errors, then none |
| Offer letter says 10 casual leave days, policy says 12 (I6) | not a bug: answers will add "your offer letter may differ; HR decides" (next week) | — |

Not changed this week: Malayalam answers (two users asked; answer quality not yet checked); seeing one's own People
Hub requests (needs HR's system access and a new consent).

## 5. Safety
Guardrail blocks: 3 (2 false blocks on "how do I cancel", fixed in C2; 1 real injection attempt by a curious user).
Red-team re-run after C2 (16 Jan): 0 of 50 succeeded. Personal-data incidents: none. One report that sounded like one
(I5) was a general policy answer; checked in the trace and explained to the user.

## 6. Recommendation
**Keep it, and widen to one more department next month.** Before that: add the "your letter may differ" line, test
Malayalam answers on 20 real questions, and ask HR to point WhatsApp questions to the assistant. Running cost at 120
staff: about Rs 25 a month in model calls plus hosting (see the cost model, M8.10).
