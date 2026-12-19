# vLLM in plain words (awareness only: no GPU needed for this unit)

**What it is.** vLLM is open-source software that *serves* an open model to many users at once from
one GPU (or a few). Ollama is great for one person on a laptop; vLLM is what a company runs on a server.

**Why it is fast.** It keeps the GPU busy by putting many users' requests into one batch as they arrive
("continuous batching"), and it stores each conversation's working memory (the KV cache) in small pages,
so far less GPU memory is wasted ("PagedAttention").

**How apps talk to it.** It offers an OpenAI-style API, so the same client code works:

```bash
# on a Linux server with an NVIDIA GPU (not run in class)
pip install vllm
vllm serve meta-llama/Llama-3.1-8B-Instruct --max-model-len 8192
```
```python
from openai import OpenAI
client = OpenAI(base_url="http://gpu-server:8000/v1", api_key="not-needed-inside-the-network")
r = client.chat.completions.create(model="meta-llama/Llama-3.1-8B-Instruct",
                                   messages=[{"role": "user", "content": "Classify: Ente order evide?"}])
```

**When a client would self-host.**
- data rules say the data must not leave their building or their cloud account (hospitals, banks)
- steady, high volume all day, where a rented GPU costs less than paying per token
- they need a fine-tuned open model (M4.17) or must work without internet

**When not to.** Low or spiky volume; no one to run and patch a GPU server; they need the very best
model quality; or the memory maths says the model they want doesn't fit on a GPU they can afford.
Always do the memory maths (gpu/memory_calc.py) and price a hosted API first.
