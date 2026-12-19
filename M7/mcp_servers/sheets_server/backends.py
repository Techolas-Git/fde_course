"""Where the Sheets MCP server gets its data (M7.07 -> M7.12). Same 4 methods, two backends:

  FakeSheets    a local JSON copy of the course spreadsheets (default; offline; used by the tests)
  GoogleSheets  the real Google Sheets API with a SERVICE ACCOUNT shared on ONE course spreadsheet (decision D2)

    SHEETS_BACKEND=google
    GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json    # never commit this file
    pip install google-api-python-client google-auth                 # VERIFY on a lab PC with the course account

Ranges use A1 notation: "Sales!A1:F10", "Sales" (the whole tab), "Products!A:C".
"""
import json
import os
import re
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data" / "sheets"


def col_index(letters):
    n = 0
    for ch in letters.upper():
        n = n * 26 + ord(ch) - 64
    return n - 1


def parse_a1(a1):
    """'Sales!A2:C5' -> ('Sales', (row0, col0, row1, col1)) with None for open ends. Raises ValueError."""
    m = re.fullmatch(r"\s*([A-Za-z0-9 _-]+?)\s*(?:!\s*([A-Z]+)(\d*)\s*(?::\s*([A-Z]+)(\d*))?)?\s*", a1 or "")
    if not m:
        raise ValueError(f"not a range: {a1!r}. Use A1 notation like 'Sales!A1:F10' or just 'Sales'")
    sheet, c0, r0, c1, r1 = m.groups()
    if not c0:
        return sheet, (0, 0, None, None)
    c1 = c1 or c0
    r1 = r1 if c1 and (r1 or not r0) else (r1 or r0)
    return sheet, (int(r0) - 1 if r0 else 0, col_index(c0), int(r1) if r1 else None, col_index(c1) + 1)


class FakeSheets:
    def __init__(self, path=None):
        self.path = Path(path or os.getenv("SHEETS_FAKE_FILE", DATA / "work_copy.json"))
        if not self.path.exists():
            self.path.write_text((DATA / "course_sheets.json").read_text(encoding="utf-8"), encoding="utf-8")

    def _load(self):
        return json.loads(self.path.read_text(encoding="utf-8"))["spreadsheets"]

    def _book(self, spreadsheet_id):
        books = self._load()
        if spreadsheet_id not in books:
            raise KeyError(f"spreadsheet {spreadsheet_id!r} not found")
        return books[spreadsheet_id]

    def title(self, spreadsheet_id):
        return self._book(spreadsheet_id)["title"]

    def list_sheets(self, spreadsheet_id):
        book = self._book(spreadsheet_id)
        return [{"name": n, "rows": len(rows) - 1, "columns": rows[0]} for n, rows in book["sheets"].items()]

    def read_range(self, spreadsheet_id, a1):
        sheet, (r0, c0, r1, c1) = parse_a1(a1)
        rows = self._book(spreadsheet_id)["sheets"].get(sheet)
        if rows is None:
            raise KeyError(f"no tab {sheet!r}")
        return [r[c0:c1] for r in rows[r0:r1]]

    def append_row(self, spreadsheet_id, sheet, values):
        data = json.loads(self.path.read_text(encoding="utf-8"))
        tab = data["spreadsheets"][spreadsheet_id]["sheets"][sheet]
        tab.append(list(values))
        self.path.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
        return {"updated_range": f"{sheet}!A{len(tab)}", "rows_now": len(tab) - 1}


class GoogleSheets:                                                     # pragma: no cover - VERIFY
    """The real API. Share the ONE course spreadsheet with the service account's email; it can reach nothing else."""

    def __init__(self):
        from google.oauth2 import service_account
        from googleapiclient.discovery import build
        creds = service_account.Credentials.from_service_account_file(
            os.environ["GOOGLE_APPLICATION_CREDENTIALS"], scopes=["https://www.googleapis.com/auth/spreadsheets"])
        self.api = build("sheets", "v4", credentials=creds, cache_discovery=False).spreadsheets()

    def title(self, spreadsheet_id):
        return self.api.get(spreadsheetId=spreadsheet_id, fields="properties.title").execute()["properties"]["title"]

    def list_sheets(self, spreadsheet_id):
        meta = self.api.get(spreadsheetId=spreadsheet_id, fields="sheets.properties").execute()
        out = []
        for s in meta["sheets"]:
            name = s["properties"]["title"]
            head = self.read_range(spreadsheet_id, f"{name}!1:1")
            out.append({"name": name, "rows": s["properties"]["gridProperties"]["rowCount"] - 1,
                        "columns": head[0] if head else []})
        return out

    def read_range(self, spreadsheet_id, a1):
        return self.api.values().get(spreadsheetId=spreadsheet_id, range=a1).execute().get("values", [])

    def append_row(self, spreadsheet_id, sheet, values):
        # RAW, never USER_ENTERED: text like "=IMPORTXML(...)" stays text instead of becoming a live formula
        r = self.api.values().append(spreadsheetId=spreadsheet_id, range=f"{sheet}!A1", valueInputOption="RAW",
                                     insertDataOption="INSERT_ROWS", body={"values": [list(values)]}).execute()
        return {"updated_range": r["updates"]["updatedRange"], "rows_now": None}


def get_backend():
    return GoogleSheets() if os.getenv("SHEETS_BACKEND") == "google" else FakeSheets()
