# Admissions assistant for an education centre

*Capstone, M9 · a course-made partner case: Nellikka Learning Centre is a practice business played by a trainer; the data is synthetic.*

## The customer and the problem
The centre's two counsellors answered enquiries by hand. Half of all enquiries waited more than 18 hours for a first reply, and the centre's own records showed fast replies joined twice as often (21% vs 9%). The director asked for "a chatbot"; what she needed was every enquiry answered at once, with counsellors still in control.

## Constraints
No promises of jobs, placement or admission, ever. Fees and batches change, so facts had to come from the centre's CRM, not the model. Counsellors approve every follow-up message. Budget: about Rs 1,000 a month.

## What I did and why
Three small agents instead of one big one: intake rules (cheap and predictable), a course advisor that reads the CRM through an MCP server, and a follow-up drafter that pauses for a counsellor. We signed five measurable targets with the director before writing code, and the eval gate in CI checks each one.

## Outcome
Facts right on 40 of 40 golden cases; 0 replies with a promise in 340 tests; 37 of 37 follow-ups waited for a counsellor. Running cost about Rs 720 a month. Joining rate (the director's real goal) is measured after handover, so we didn't claim it.

## My part
I owned the course advisor agent and the MCP connection, wrote 14 of the 40 golden cases with the director, and gave the executive presentation.

## What I'd do next
Reply in Malayalam when the whole message is Malayalam: parents gave up in testing when they got English back.

Evidence: [repo](https://github.com/arjun-example/admissions-assistant) · [2-minute video](https://example.com/video1) · [1-page summary](https://example.com/summary1)
