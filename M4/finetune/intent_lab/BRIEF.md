# Optional student lab: fine-tuned intent classifier (stretch task, M4.17)

**The job:** Nila Kart's support assistant (M4.13) routes each message by intent. Could a small fine-tuned open model do that
routing cheaply and on Nila Kart's own machine?

**Data (course-made):** `finetune/data/messages_train.jsonl` (267), `messages_val.jsonl` (38), `messages_test.jsonl` (76).
Labels: `order_status`, `return_refund`, `complaint`, `product_question`, `other`. English and Manglish.

**Do:**
1. Copy `M4_17_Intent_Lab_Starter.ipynb` into Colab (T4 GPU). Fill in the 3 TODOs, using the class notebook as your guide.
2. Fill in the 3-way table on the same 76 test messages: accuracy, ms per message, ₹ per 1,000 (with the date and source of the GPU price).
3. Write 5 lines: would you put the fine-tuned model in the router? Use the numbers.

**Watch out:** "other" has the fewest examples (about 50); check its accuracy on its own. Never look at the test set while choosing settings: use validation.
