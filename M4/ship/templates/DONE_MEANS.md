# Booking assistant: "done" means (check every box before code freeze, M4.18)

**Works**
- [ ] A live booking works end to end in English AND in Malayalam or Manglish
- [ ] Both tools work (`check_availability`, `create_booking`, or the two in your scoping doc)
- [ ] Nothing is booked without the customer's own "yes"
- [ ] Every hidden-fact rule from the call is enforced in code (not only in the prompt)

**Tested**
- [ ] 20-conversation eval set runs with one command; the score is in the README
- [ ] Injection tests from the attack list pass (or the failures are listed honestly)
- [ ] Unit tests pass (`pytest -q`)
- [ ] The AI use log shows what you asked Antigravity/Gemini Code Assist for, what you changed, and what you rejected

**Deployed**
- [ ] Live link works from a phone on mobile data
- [ ] Spending cap set in the provider console AND in the app (`limits.py`); rate limit on
- [ ] API keys only in environment variables on the server, never in the repo or the browser
- [ ] Prompt caching on, with the stable part first; saving measured

**Explained**
- [ ] README v2: Evals section + "Result against the success metric" in plain words
- [ ] 2-minute demo video linked in the README
- [ ] PR opened, with the README's assumptions list
- [ ] 8-minute demo rehearsed with a partner playing the owner
