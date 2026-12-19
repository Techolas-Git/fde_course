# Booking assistant · build sprint checklist (M4.12 and M4.14)

Build ONLY what your signed-off scoping doc says. If you want to change scope, ask the "owner" (trainer) first.

## Sprint 1 (M4.12, second half)
- [ ] Database schema from the scoping doc (tables, keys, a UNIQUE rule that stops double booking)
- [ ] A database user for the app with only the rights it needs (SELECT, INSERT on bookings)
- [ ] Tool 1 (read-only), e.g. `check_availability`: strict input schema, clear error codes
- [ ] Tool 2 (changes data), e.g. `create_booking`: `read_only=False`, so the loop asks for confirmation
- [ ] The chat with the tool loop (`run_tool_loop`, step limit, errors back to the model)
- [ ] System prompt with today's date in IST, so "nale" and "next Friday" work
- [ ] Replies in English and Malayalam/Manglish, matching the customer
- [ ] Tests for each tool (see booking_assistant/tests/test_example_tools.py for the kinds of test)
- [ ] Stand-up every 30 minutes: done / next / blocked

## Sprint 2 (M4.14)
- [ ] Confirmation before booking: the assistant repeats date, time, party size and name, and waits for YES
- [ ] "No tables free" -> offer other slots; bad or past dates -> ask again
- [ ] Whatever the owner's hidden facts asked for (e.g. a daily booking list for staff)
- [ ] A short eval set: 10 booking conversations with the expected result (English + Manglish)
- [ ] AI use log up to date; commit after each working step

## Target by the end of M4.15
Scoped database · both tools · chat with the tool loop · English and Malayalam/Manglish · confirmation before booking.
M4.16–M4.20 add prompt-injection defences, evals, deployment and demo day.
