# Practice mini-project: email summariser (not graded)
Every evening, n8n reads the day's Gmail (not promotions), asks an LLM to group the emails into "reply today / FYI / ignore", and emails you a digest of under 120 words.
- Trigger: Schedule (7 pm daily). A Gmail Trigger works too, but then you get one run per email.
- Limit to 30 emails and 300 characters each, so the prompt stays small and cheap.
- If the LLM step fails, still send the digest with the line "The summary step failed today."
- Done means: export in Git, one screenshot, and 3 lines on what it cost per day in ₹.
