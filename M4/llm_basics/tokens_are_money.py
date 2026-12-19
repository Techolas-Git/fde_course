"""Tokens are money: the cost of one support message on three small models."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from llm.pricing import cost_inr, rupees

input_tokens, output_tokens = 450, 80          # system prompt + question, and a short reply
for model in ["claude-haiku-5-5", "gpt-6.1-terra", "gemini-3.1-flash-lite"]:
    one = cost_inr(model, input_tokens, output_tokens)
    print(f"{model:22} one message {rupees(one)}   1 lakh messages {rupees(one * 100_000)}")
