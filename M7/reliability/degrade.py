"""M7.11 · Graceful degradation: when a part is down, do less, say so, and never guess.

  search down + a saved search for this question  ->  answer from the saved results, labelled with their date
  search down + nothing saved                     ->  "Search is unavailable right now; I won't guess."
  the big model down                               ->  a smaller model (M4.15 fallbacks)
  everything down                                  ->  an honest message + the team is alerted
"""
import json
import time
from pathlib import Path

CACHE = Path(__file__).resolve().parent.parent / "data" / "search_cache.json"
DOWN_MESSAGE = "Search is unavailable right now, so I won't guess. Please try again in a few minutes."


class SearchCache:
    def __init__(self, path=CACHE):
        self.path = Path(path)
        self.rows = json.loads(self.path.read_text()) if self.path.exists() else {}

    def put(self, query, results, when=None):
        self.rows[query.lower()] = {"results": results, "saved": when or time.strftime("%Y-%m-%d")}
        self.path.write_text(json.dumps(self.rows, indent=1, ensure_ascii=False))

    def get(self, query):
        return self.rows.get(query.lower())


def label(answer, saved):
    return f"(Search is down: this answer uses search results saved on {saved}.)\n{answer}"
