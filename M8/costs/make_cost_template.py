"""Builds templates/COST_MODEL.xlsx: the same model as costs/cost_model.py, as formulas a client can change.
Yellow cells are inputs; everything else is calculated. Opens in Excel, Google Sheets and LibreOffice."""
import os

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

OUT = os.path.join(os.path.dirname(__file__), "..", "templates", "COST_MODEL.xlsx")
IN = PatternFill("solid", fgColor="FFF4C2")
H = Font(bold=True)


def build():
    wb = Workbook()
    ws = wb.active
    ws.title = "Cost per customer"
    ws.column_dimensions["A"].width = 46
    ws.column_dimensions["B"].width = 16
    ws.column_dimensions["C"].width = 60
    rows = [
        ("COST MODEL: one customer, one month (Rs)", None, "Yellow = inputs. Date your prices."),
        ("Customer", "Nilaveli Softworks", ""),
        ("Employees", 400, ""),
        ("Share who use it in a month", 0.5, "from the pilot's usage, then from traces"),
        ("Questions per active user per workday", 1, ""),
        ("Workdays per month", 22, ""),
        ("Input tokens per question", 370, "average from the gateway's spend log"),
        ("Output tokens per question", 25, ""),
        ("Main model input price (US$ per 1M tokens)", 0.10, "claude-haiku-5-5, checked 15 Dec 2026"),
        ("Main model output price (US$ per 1M tokens)", 0.50, ""),
        ("Share sent to the bigger model", 0, ""),
        ("Bigger model input price (US$ per 1M)", 2.00, "claude-sonnet-5-5"),
        ("Bigger model output price (US$ per 1M)", 10.00, ""),
        ("Cache hit share", 0.10, "answers served from the gateway cache cost nothing"),
        ("Hosting share for this customer (Rs/month)", 600, "deploy/cost_estimate.py"),
        ("Tracing units per question", 4, "Langfuse: 1 trace + observations"),
        ("Rs per US$", 93, "course rate"),
        ("Buffer", 0.20, "retries, fallbacks, growth, price changes"),
        ("Target gross margin", 0.60, ""),
        (None, None, None),
        ("Questions per month", "=B3*B4*B5*B6", ""),
        ("Model cost per call (Rs)", "=((1-B11)*(B7*B9+B8*B10)+B11*(B7*B12+B8*B13))/1000000*B17", ""),
        ("Model calls (Rs)", "=B21*(1-B14)*B22", ""),
        ("Hosting (Rs)", "=B15", ""),
        ("Tracing units", "=B21*B16", ""),
        ("Tracing (Rs)", "=IF(B25<=50000,0,(29+CEILING(MAX(0,B25-100000)/100000,1)*8)*B17)",
         "Langfuse Hobby free to 50k units; Core US$29 incl. 100k, then US$8 per 100k (17 Dec 2026)"),
        ("Buffer (Rs)", "=(B23+B24+B26)*B18", ""),
        ("TOTAL per month (Rs)", "=B23+B24+B26+B27", ""),
        ("Per question (Rs)", "=B28/B21", ""),
        ("Per employee (Rs)", "=B28/B3", ""),
        ("Price floor at target margin (Rs/month)", "=B28/(1-B19)", "never quote below this"),
    ]
    for i, (a, b, c) in enumerate(rows, 1):
        ws.cell(i, 1, a)
        if b is not None:
            ws.cell(i, 2, b)
        ws.cell(i, 3, c).alignment = Alignment(wrap_text=True)
        if 2 <= i <= 19:
            ws.cell(i, 2).fill = IN
        if i in (1, 28, 31):
            ws.cell(i, 1).font = H
            ws.cell(i, 2).font = H
    for r in (4, 11, 14, 18, 19):
        ws.cell(r, 2).number_format = "0%"
    for r in (22, 29, 30):
        ws.cell(r, 2).number_format = "0.000"
    for r in (21, 23, 24, 25, 26, 27, 28, 31):
        ws.cell(r, 2).number_format = "#,##0"

    roi = wb.create_sheet("ROI case")
    roi.column_dimensions["A"].width = 46
    roi.column_dimensions["B"].width = 16
    roi.column_dimensions["C"].width = 60
    rrows = [
        ("ROI CASE: agree every input with the client", None, ""),
        ("Policy questions that reach HR per month", 600, "count them for 2 weeks before the pilot"),
        ("Minutes HR spends per question", 6, ""),
        ("HR time cost (Rs per hour)", 450, "salary + overheads; ask finance"),
        ("Share the assistant answers without HR", 0.6, "from evals first, then from the pilot"),
        ("Running cost per month (Rs)", "='Cost per customer'!B28", ""),
        ("Setup cost (Rs, one time)", 150000, "build, data clean-up, training"),
        (None, None, None),
        ("HR hours saved per month", "=B2*B5*B3/60", ""),
        ("Saving per month (Rs)", "=B9*B4", ""),
        ("Net saving per month (Rs)", "=B10-B6", ""),
        ("Payback (months)", '=IF(B11>0,B7/B11,"never")', "under 12 months is an easy yes for most clients"),
    ]
    for i, (a, b, c) in enumerate(rrows, 1):
        roi.cell(i, 1, a)
        if b is not None:
            roi.cell(i, 2, b)
        roi.cell(i, 3, c)
        if 2 <= i <= 7 and i != 6:
            roi.cell(i, 2).fill = IN
    roi["A1"].font = H
    roi["B5"].number_format = "0%"
    for r in (6, 7, 9, 10, 11):
        roi.cell(r, 2).number_format = "#,##0"
    roi["B12"].number_format = "0.0"
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    return OUT


if __name__ == "__main__":
    print("wrote", build())
