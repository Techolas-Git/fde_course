"""Build a simple portfolio site from your case studies (M10.02).

    python3 portfolio/build.py                     # cases/*.md -> site/ (index + one page per case)
    python3 portfolio/build.py --name "Your Name" --headline "..." --links "GitHub=https://...,LinkedIn=https://..."

No framework and no internet needed: plain HTML and CSS you can host on GitHub Pages. Edit cases/*.md, rebuild,
push the site/ folder."""
import argparse
import html
import re
from pathlib import Path

HERE = Path(__file__).parent
CSS = """body{font-family:system-ui,-apple-system,Segoe UI,sans-serif;max-width:760px;margin:40px auto;padding:0 20px;color:#1f2937;line-height:1.6}
h1{font-size:2rem;margin-bottom:0}h2{margin-top:2rem;font-size:1.2rem;color:#0f766e}.sub{color:#4b5563;margin-top:.3rem}
.card{border:1px solid #e5e7eb;border-radius:10px;padding:16px 20px;margin:14px 0}.card h3{margin:0 0 6px}.label{font-size:.85rem;color:#6b7280}
a{color:#0f766e}em{color:#6b7280}footer{margin-top:3rem;font-size:.85rem;color:#6b7280}"""


def inline(s):
    s = html.escape(s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)


def md_to_html(md):
    out, in_list = [], False
    for line in md.splitlines():
        if line.startswith("- "):
            if not in_list:
                out.append("<ul>"); in_list = True
            out.append(f"<li>{inline(line[2:])}</li>"); continue
        if in_list:
            out.append("</ul>"); in_list = False
        if line.startswith("## "):
            out.append(f"<h2>{inline(line[3:])}</h2>")
        elif line.startswith("# "):
            out.append(f"<h1>{inline(line[2:])}</h1>")
        elif line.strip():
            out.append(f"<p>{inline(line)}</p>")
    if in_list:
        out.append("</ul>")
    return "\n".join(out)


def page(title, body):
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><style>{CSS}</style></head><body>{body}<footer>Built from markdown with portfolio/build.py</footer></body></html>'


def build(name, headline, links, cases_dir, out_dir):
    out_dir.mkdir(exist_ok=True)
    cards = []
    for f in sorted(cases_dir.glob("*.md")):
        md = f.read_text()
        title = re.search(r"^# (.+)$", md, re.M).group(1)
        label = (re.search(r"^\*(.+)\*$", md, re.M) or [None, ""])[1]
        outcome = re.search(r"## Outcome\n(.+?)(\n## |\Z)", md, re.S)
        first = outcome.group(1).strip().split(". ")[0].rstrip(".") + "." if outcome else ""
        slug = f.stem
        (out_dir / f"{slug}.html").write_text(page(title, md_to_html(md) + '<p><a href="index.html">← All case studies</a></p>'))
        cards.append(f'<div class="card"><h3><a href="{slug}.html">{html.escape(title)}</a></h3><div class="label">{inline(label)}</div><p>{html.escape(first)}</p></div>')
    link_html = " · ".join(f'<a href="{u}">{html.escape(k)}</a>' for k, u in links)
    body = f"<h1>{html.escape(name)}</h1><p class='sub'>{html.escape(headline)}</p><p>{link_html}</p><h2>Case studies</h2>{''.join(cards)}"
    (out_dir / "index.html").write_text(page(name, body))
    return len(cards)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--name", default="Arjun Nair (sample)")
    a.add_argument("--headline", default="Junior AI engineer: LLM applications with evals, tracing and cost limits. Kochi.")
    a.add_argument("--links", default="GitHub=https://github.com/arjun-example,Resume=https://example.com/resume.pdf")
    a.add_argument("--cases", default=str(HERE / "cases"))
    a.add_argument("--out", default=str(HERE / "site"))
    x = a.parse_args()
    links = [tuple(p.split("=", 1)) for p in x.links.split(",") if "=" in p]
    n = build(x.name, x.headline, links, Path(x.cases), Path(x.out))
    print(f"built {n} case studies + index.html in {x.out}")


if __name__ == "__main__":
    main()
