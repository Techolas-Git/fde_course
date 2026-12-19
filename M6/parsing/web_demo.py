"""M6.02 demo: a travel page -> clean sections with source URL and attribution. Checks robots.txt first.

Uses the course copy in data/web/ (no internet needed). For a real site, use ragkit.web.PoliteFetcher.
Run:  python3 parsing/web_demo.py
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from ragkit import web

URL = "https://travel.example.org/wiki/Kochi"
robots = open("data/web/robots.txt").read()
for u in [URL, "https://travel.example.org/login", "https://travel.example.org/api/pages"]:
    ok, delay = web.robots_allows(robots, u)
    print(f"robots.txt {'ALLOWS ' if ok else 'BLOCKS '} {u}   (crawl delay {delay}s)")

html = open("data/web/kochi_guide.html", encoding="utf-8").read()
_, main = web.main_content(html)
print(f"\nwhole page: {len(html)} characters of HTML; main content text: {len(main.get_text(' ', strip=True))} characters")
print("dropped: cookie banner, top menu, sidebar, 2 ads, footer links, script")

sections = web.to_sections(html, URL)
print(f"\n{len(sections)} sections:")
for s in sections:
    print(f"  {s['title']:12s} {len(s['text']):4d} chars  {s['url']}")
print("\none section as stored:")
print(json.dumps(sections[2], indent=2, ensure_ascii=False))
