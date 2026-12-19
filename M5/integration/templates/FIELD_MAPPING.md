# Field mapping: <source system> → <CRM>

**Client:** <name> · **Author:** <you> · **Date:** <dd Mon yyyy> · **Version:** v0.1
**Unique key for upsert:** <e.g. contacts.phone_e164 (custom, unique)> · **Deal key:** <e.g. deals.enquiry_key = phone_e164|course>

## 1. Sources
| Source | How it arrives | Example payload |
|---|---|---|
| Web form | webhook (JSON) | `data/event_anjali.json` |
| Telegram | bot message + shared contact | |

## 2. Field map
| Source field | Example value | CRM object.property | Type | Transform / rule | Required? | If missing or invalid |
|---|---|---|---|---|---|---|
| name | "anjali menon" | contact.firstname / lastname | text | split on first space; Title Case | yes | reject, log |
| phone | "98470 00012" | contact.phone_e164 (unique) + contact.phone | text | `to_e164_in()` → +91XXXXXXXXXX | yes | reject, log |
| email | "Anjali.Menon@example.in" | contact.email | text | trim, lower-case | no | leave empty |
| course | "Data Analytics" | contact.course_interest, deal.dealname | text | must be one of the course list | yes | "unknown" + flag |
| preferred_language | "ml" | contact.language | enum en/ml | if empty, detect Malayalam script | no | "en" |
| consent | true | contact.consent_given | bool | store the exact wording shown + time | yes | false: reply only, no marketing |
| (LLM) score | "hot" | contact.lead_score | enum hot/warm/cold | checked; fallback "warm" | — | "warm" |
| (system) | | deal.dealstage | stage **ID** | "New enquiry" → `appointmentscheduled` on create only | — | — |

## 3. Rules
- Which side wins on update? (e.g. CRM edits by counsellors are never overwritten: only send the fields we own)
- Duplicates: how two records are judged the same person
- Time zone: all times stored ISO 8601 with offset; shown in IST
- Personal data: which fields are personal; who can see them; retention

## 4. Open questions for the client
1.
2.
