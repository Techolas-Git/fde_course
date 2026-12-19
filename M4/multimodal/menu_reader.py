"""Exercise M2: read the Nila Cafe menu PDF into a list of dishes and prices.

Step 1 is NOT a model: this PDF has real text, so pdfplumber reads it exactly and free.
Use a vision model only for scanned menus or menu photos (then validate the same way).
    python3 multimodal/menu_reader.py
"""
import os
import re

import pdfplumber
from pydantic import BaseModel, Field

HERE = os.path.dirname(os.path.abspath(__file__))


class Dish(BaseModel):
    section: str
    name: str = Field(min_length=2)
    price: int = Field(gt=0, lt=5000)


def read_menu(path):
    with pdfplumber.open(path) as pdf:
        lines = "\n".join(p.extract_text() or "" for p in pdf.pages).splitlines()
    dishes, section = [], None
    for ln in lines:
        m = re.match(r"^(.*\S)\s+(\d{2,4})$", ln.strip())
        if m:
            dishes.append(Dish(section=section or "?", name=m.group(1), price=int(m.group(2))))
        elif ln.strip() and "·" not in ln and "Cafe" not in ln:
            section = ln.strip()
    return dishes


if __name__ == "__main__":
    dishes = read_menu(os.path.join(HERE, "menu", "nila_cafe_menu.pdf"))
    for d in dishes:
        print(f"{d.section:<18} {d.name:<38} ₹{d.price}")
    print(f"{len(dishes)} dishes, cheapest ₹{min(d.price for d in dishes)}, dearest ₹{max(d.price for d in dishes)}")
