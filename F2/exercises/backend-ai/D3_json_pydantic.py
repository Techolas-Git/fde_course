# D3 · Ask for JSON and validate it. Model: Place(name: str, district: str, best_month: str, entry_fee_inr: int >= 0)
# Validate these 3 sample replies (and later a real reply from the LLM). Print OK or the problem.
SAMPLES = [
    '{"name": "Athirappilly Falls", "district": "Thrissur", "best_month": "August", "entry_fee_inr": 50}',
    '{"name": "Munnar", "district": "Idukki", "best_month": "September", "entry_fee_inr": "free"}',
    'Here is a place: Kumarakom, Kottayam',
]
