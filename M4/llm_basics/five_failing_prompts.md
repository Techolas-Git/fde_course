# Exercise 1.1: five prompts that make a model fail

Try each prompt in any chat model (Claude.ai, ChatGPT, Gemini: the free web versions are fine).
Write what came back and **why** it failed, using today's words: tokens, training data,
knowledge cut-off, no memory, next-token prediction, hallucination.

| # | Type of failure | Your prompt | What came back | Why it failed |
|---|-----------------|-------------|----------------|---------------|
| 1 | Counting letters (tokens, not letters) | e.g. "How many times does 'a' appear in 'Thiruvananthapuram'?" | | |
| 2 | Recent events (knowledge cut-off) | e.g. "Who won yesterday's ISL match?" (no web search) | | |
| 3 | Made-up source (hallucination) | e.g. "Give me 3 research papers on fish markets in Kochi, with DOIs." | | |
| 4 | Private facts it can't know | e.g. "What time does Nila Kart's Kakkanad shop open?" | | |
| 5 | Long exact arithmetic | e.g. "What is 48,736 × 9,247?" | | |

Then: for each one, how would an app fix it? (Give it the data, use a tool, or say "I don't know".)
