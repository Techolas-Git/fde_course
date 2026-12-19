"""Log tokens and ₹ for every message, so the client's bill is never a surprise."""
import json
import time

from llm.pricing import cost_inr


class CostLog:
    def __init__(self, path=None):
        self.path = path
        self.rows = []

    def add(self, conversation_id, model, input_tokens, output_tokens):
        row = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "conversation": conversation_id, "model": model,
               "input_tokens": input_tokens, "output_tokens": output_tokens,
               "cost_inr": round(cost_inr(model, input_tokens, output_tokens), 6)}
        self.rows.append(row)
        if self.path:
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return row

    def total_inr(self, conversation_id=None):
        return round(sum(r["cost_inr"] for r in self.rows
                         if conversation_id is None or r["conversation"] == conversation_id), 6)
