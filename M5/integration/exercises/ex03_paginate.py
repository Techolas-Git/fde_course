"""Ex 3 · Read 250 contacts with pagination (and survive a rate limit).
Practice server:  python mock/mock_server.py --seed 250 --burst 2 --window 1
Then:             python -m exercises.ex03_paginate"""
from common.env import load_env
load_env()
from crm.hubspot import HubSpot

hs = HubSpot()
# TODO: WITHOUT using hs.list_all, write the loop yourself:
#   GET /crm/v3/objects/contacts?limit=100 (&after=...) via hs._call, collect results,
#   follow page["paging"]["next"]["after"] until there is none.
#   Print: total read, number of pages, and that every id is unique.
