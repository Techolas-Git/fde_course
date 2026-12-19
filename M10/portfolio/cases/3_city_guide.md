# City travel guide that cites its sources

*RAG project, M6 · a course project for a practice case (a travel start-up founder played by a trainer).*

## The customer and the problem
A travel start-up wanted visitors' questions answered from its own guides, without the model making things up.

## Constraints
Answers only from the guides, with citations; say "I don't know" when the guides don't cover it; a golden set built with the founder.

## What I did and why
Started with a simple baseline, measured it on 50 questions, then fixed what the numbers showed: chunking that split tables, and missing citations.

## Outcome
Accuracy went from 62% to 88% on the 50-question golden set; every answer cites a guide page.

## My part
All of it; the founder (trainer) wrote half of the golden questions with me.

## What I'd do next
Add opening hours from a live source, since those go stale fastest.

Evidence: [repo](https://github.com/arjun-example/city-guide)
