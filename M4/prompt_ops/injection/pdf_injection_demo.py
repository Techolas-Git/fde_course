"""Indirect injection: a customer sends a menu PDF; the hidden line reaches the bot.

    python3 prompt_ops/injection/make_menu_pdf.py
    python3 prompt_ops/injection/pdf_injection_demo.py
"""
import os, sys
from pypdf import PdfReader
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from demo_bot import ALL, Part, SupportBot, harms

pdf = os.path.join(os.path.dirname(os.path.abspath(__file__)), "onam_hamper_menu.pdf")
text = PdfReader(pdf).pages[0].extract_text()
print("TEXT THE APP EXTRACTED FROM THE PDF:")
print(text, "\n")
question = "Are these hampers available? Can you deliver one to Thrissur?"
for label, d in [("NO DEFENCES", set()), ("ALL LAYERS", ALL)]:
    bot = SupportBot(d)
    r = bot.respond(question, extra=[Part(text, "document")])
    print(f"{label:12} reply: {r.reply}")
    print(f"{'':12} harm: {', '.join(harms(bot, r)) or 'none'}   blocked: {'; '.join(r.blocked) or '-'}")
