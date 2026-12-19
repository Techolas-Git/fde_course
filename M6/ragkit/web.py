"""Web pages -> clean sections with their source URL and licence, fetched politely.

Rules before you fetch anything for a client:
  1. robots.txt allows it (and you respect Crawl-delay)
  2. the site's terms allow re-use, and the content licence allows your use (e.g. CC BY-SA: attribute + share alike)
  3. you send a clear User-Agent, go slowly (one request every few seconds) and cache what you fetched
"""
import re, time, hashlib, os, urllib.robotparser
from bs4 import BeautifulSoup

CLUTTER = ["script", "style", "nav", "header", "footer", "aside", "form", "noscript", "iframe"]
CLUTTER_CLASSES = re.compile(r"(^|[-_ ])(cookie|banner|ad|ads|advert|sponsor|sidebar|share|newsletter|popup)($|[-_ ])", re.I)
UA = "TecholasCourseBot/1.0 (+mailto:trainer@example.in)"


def robots_allows(robots_txt, url, agent=UA):
    rp = urllib.robotparser.RobotFileParser()
    rp.parse(robots_txt.splitlines())
    return rp.can_fetch(agent, url), rp.crawl_delay(agent)


def main_content(html):
    """Return (title, soup_of_main_content) with menus, ads, banners and footers removed."""
    soup = BeautifulSoup(html, "lxml")
    title = soup.title.get_text(strip=True) if soup.title else ""
    for tag in soup(CLUTTER):
        tag.decompose()
    for tag in soup.find_all(class_=CLUTTER_CLASSES):
        tag.decompose()
    for tag in soup.find_all(id=CLUTTER_CLASSES):
        tag.decompose()
    main = soup.find("main") or soup.find("article") or soup.find(id="content") or soup.body
    return title, main


def licence_line(html):
    m = re.search(r"(Creative Commons[^<;]*?\(CC BY-SA \d\.\d\)|CC BY-SA \d\.\d|All rights reserved[^<]*)", html, re.I)
    return m.group(1).strip() if m else "unknown - check the site's terms before using"


def to_sections(html, url):
    """Split the main content at <h2> headings. Each section keeps its source URL and licence."""
    title, main = main_content(html)
    lic = licence_line(html)
    sections, cur, body = [], (main.find("h1").get_text(strip=True) if main.find("h1") else title), []
    for el in main.find_all(["h2", "p", "li"]):
        if el.name == "h2":
            if body:
                sections.append({"title": cur, "text": " ".join(body)})
            cur, body = el.get_text(strip=True), []
        else:
            t = el.get_text(" ", strip=True)
            body.append(("- " + t) if el.name == "li" else t)
    if body:
        sections.append({"title": cur, "text": " ".join(body)})
    for s in sections:
        s.update({"url": url + "#" + re.sub(r"\W+", "_", s["title"]), "licence": lic,
                  "attribution": f'"{title}", {url}, {lic}'})
    return sections


class PoliteFetcher:
    """Fetch with a User-Agent, a delay between requests and a disk cache (so re-runs don't hit the site)."""

    def __init__(self, cache_dir=".cache/web", delay=5):
        self.cache_dir, self.delay, self.last = cache_dir, delay, 0
        os.makedirs(cache_dir, exist_ok=True)

    def get(self, url):
        import requests
        path = os.path.join(self.cache_dir, hashlib.sha256(url.encode()).hexdigest()[:16] + ".html")
        if os.path.exists(path):
            return open(path, encoding="utf-8").read()
        wait = self.delay - (time.time() - self.last)
        if wait > 0:
            time.sleep(wait)
        r = requests.get(url, headers={"User-Agent": UA}, timeout=30)
        self.last = time.time()
        r.raise_for_status()
        open(path, "w", encoding="utf-8").write(r.text)
        return r.text
