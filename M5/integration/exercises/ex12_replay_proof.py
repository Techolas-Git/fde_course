"""Ex 12 · Replay an event 3 times with no duplicates — and prove it.
1. python -m webhooks.receiver          (the idempotent one)
2. python -m webhooks.replay data/event_anjali.json --times 3
3. python -m exercises.ex12_replay_proof   -> prints contacts / deals / alerts for Anjali's phone
Paste the output into your PR description. Expect: 1 / 1 / 1."""
from common.env import load_env
load_env()
from crm.hubspot import HubSpot
from idem.store import Store

hs = HubSpot(verbose=False)
# TODO: search contacts by phone_e164 "+919847000012", deals by enquiry_key "+919847000012|data analytics",
#       and print both counts plus Store().counts()
