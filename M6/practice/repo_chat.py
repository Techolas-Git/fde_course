"""Practice (M6.19): chat with a GitHub repository - "where is X handled?" with path:line citations.

The repo is rate-tracker, the practice repo you read by hand in F1.09 (copied into practice/repos/).

  code -> chunks by FILE and FUNCTION (Python's ast module), the path and line numbers as metadata
       -> README chunks by heading; config files whole
       -> hybrid search, with exact names (history_file, add_rate()) found first, like grep -> answer with path:line

  python3 practice/repo_chat.py ask "Where is the alert limit set?"
  python3 practice/repo_chat.py measure          # keyword vs vector vs hybrid on 12 questions with known answers
  python3 practice/repo_chat.py chunks           # what the chunks look like

To chat with another repo: python3 practice/repo_chat.py --repo path/to/repo ask "..."
"""
import ast, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from ragkit.embed import get_embedder
from ragkit.retriever import Retriever
from ragkit.lexical import tokens

REPO = os.path.join(HERE, "repos", "rate-tracker")


def code_chunks(repo):
    """One chunk per function (with its docstring and code), one per module header, one per README section.
    Every chunk keeps its REAL line numbers, so an answer can say path:line."""
    out = []
    for root, _, files in os.walk(repo):
        for f in sorted(files):
            full = os.path.join(root, f)
            path = os.path.relpath(full, repo)
            text = open(full, encoding="utf-8", errors="ignore").read()
            lines = list(enumerate(text.splitlines(), 1))
            if f.endswith(".py"):
                tree = ast.parse(text)
                fns = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.ClassDef))]
                inside = {i for n in fns for i in range(n.lineno, n.end_lineno + 1)}
                head = [(i, l) for i, l in lines if i not in inside and l.strip()]
                out.append(_chunk(path, None, head))
                for n in fns:
                    out.append(_chunk(path, n.name, lines[n.lineno - 1:n.end_lineno]))
            elif f.endswith(".md"):
                cur, name = [], path
                for i, l in lines:
                    if l.startswith("#"):
                        if any(x.strip() for _, x in cur):
                            out.append(_chunk(path, name, cur))
                        cur, name = [(i, l)], l.strip("# ").strip()
                    else:
                        cur.append((i, l))
                if any(x.strip() for _, x in cur):
                    out.append(_chunk(path, name, cur))
            elif f.endswith((".json", ".toml", ".yaml", ".yml", ".cfg")) and len(text) < 3000 and "data" not in path:
                out.append(_chunk(path, None, lines))
    return out


def _chunk(path, name, numbered):
    words = " ".join(re.split(r"[_/.]", path + " " + (name or "")))      # history_file -> history file too
    return {"doc": path, "section": f"{path}::{name}" if name else path, "section_no": numbered[0][0], "path": path,
            "name": name, "lines": (numbered[0][0], numbered[-1][0]), "numbered": numbered,
            "text": words + "\n" + "\n".join(l for _, l in numbered)}


IDENT = re.compile(r"\b[A-Za-z]\w*_\w+\b|\b\w+\(\)|\b\w+\.(?:py|json|md)\b")


def search(r, q, mode="hybrid+grep", k=3):
    """hybrid+grep: if the question names something exactly (history_file, add_rate(), config.json), the chunks
    that contain that exact name come first - like grep -rn in F1.09 - then hybrid search fills the rest."""
    base = r.search(q, mode=mode.replace("+grep", ""), k=k + 5)
    if "+grep" not in mode:
        return base[:k]
    names = [n.rstrip("()") for n in IDENT.findall(q)]
    exact = [dict(c) for c in r.chunks if names and any(n in c["text"].split("\n", 1)[1] for n in names)
             and not c["path"].endswith(".md")]
    seen = {c["section"] for c in exact}
    return (exact + [h for h in base if h["section"] not in seen])[:k]


def answer(r, q, mode="hybrid+grep"):
    """The line that best matches the question, from the top 3 chunks (the top chunk wins ties), as path:line."""
    hits = search(r, q, mode)
    if not hits:
        return "I couldn't find that in this repo.", []
    qt = set(tokens(q))
    best = max(((len(qt & set(tokens(l))) - 0.5 * rank, rank, i, l) for rank, h in enumerate(hits)
                for i, l in h["numbered"] if l.strip()), key=lambda x: x[0])
    _, rank, line_no, line = best
    h = hits[rank]
    what = f"`{h['name']}()` in {h['path']}" if h["name"] and h["path"].endswith(".py") else h["path"]
    others = [f"{x['path']}:{x['lines'][0]}" for j, x in enumerate(hits) if j != rank]
    return f"{what}, line {line_no}: {line.strip()}\n[source: {h['path']}:{line_no}; also see {', '.join(others)}]", hits


def build(repo):
    chunks = code_chunks(repo)
    emb = get_embedder("course", fit_texts=[c["text"] for c in chunks])
    return Retriever(chunks, emb), chunks


def is_right(hit, gold):
    return hit["path"] == gold["path"] and (gold["name"] is None or hit["name"] == gold["name"])


if __name__ == "__main__":
    args = sys.argv[1:]
    repo = REPO
    if "--repo" in args:
        i = args.index("--repo")
        repo = args[i + 1]
        args = args[:i] + args[i + 2:]
    r, chunks = build(repo)
    if args[:1] == ["chunks"]:
        for c in chunks:
            print(f"{c['section']:38} lines {c['lines'][0]}-{c['lines'][1]}")
    elif args[:1] == ["measure"]:
        G = json.load(open(os.path.join(HERE, "..", "data", "practice", "repo_questions.json")))
        print(f"{len(G)} questions about rate-tracker, {len(chunks)} chunks (functions, module headers, README sections)\n")
        print(f"{'search':12} {'hit@1':>6} {'hit@3':>6}")
        for mode in ["keyword", "vector", "hybrid", "hybrid+grep"]:
            h1 = h3 = 0
            for g in G:
                hits = search(r, g["q"], mode)
                h1 += bool(hits) and is_right(hits[0], g)
                h3 += any(is_right(h, g) for h in hits)
            print(f"{mode:12} {h1 / len(G):6.2f} {h3 / len(G):6.2f}")
    else:
        q = " ".join(args[1:]) if args[:1] == ["ask"] else "Where is the alert limit set?"
        text, _ = answer(r, q)
        print(f"Q: {q}\n{text}")
