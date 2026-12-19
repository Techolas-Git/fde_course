"""M4.07: structured outputs. Ask for JSON, validate it with Pydantic, retry once, then fail clearly."""
from .extract import ExtractionFailed, Extraction, extract, parse_json
from .schemas import Booking, Intent, Lang, Triage
