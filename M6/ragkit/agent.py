"""Multi-step (agentic) retrieval (M6.10).

The loop:  plan -> search (a TOOL) -> read -> decide: search again, or answer.

  * search is a tool with inputs (query, filters), exactly like the tools in M4.11
  * a router picks where to look: HR policies, office guides, or no search at all ("hi", "thanks")
  * stopping rules: a step limit, a rupee budget, and "enough evidence for every part of the question"
  * maths is done in CODE (calc_daily_allowance), never by the LLM
  * every step is written to a trace, so you can see (and test) what the agent did

The planner here is the course stand-in (rules): it splits comparisons, routes by keywords and rewrites a query
when the evidence is weak. With a real model the same loop runs on tool calls; only plan() and decide() change.
"""
import re
from dataclasses import dataclass, field
from .rewrite import split, multi_query, translate, looks_manglish, hyde
from .filters import extract_filters
from .citations import cited_answer, weak_evidence, REFUSE, label

# Prices used for the rupee budget (a small hosted model; checked for the course on 15 Dec 2026, Rs 93 per US$)
PRICE_IN, PRICE_OUT, USD_INR = 0.10, 0.50, 93        # US$ per 1M tokens


def rupees(tokens_in, tokens_out):
    return (tokens_in * PRICE_IN + tokens_out * PRICE_OUT) / 1e6 * USD_INR


def est_tokens(text):
    return max(1, len(text) // 4)                   # about 4 characters per token in English


@dataclass
class Trace:
    steps: list = field(default_factory=list)
    tokens_in: int = 0
    tokens_out: int = 0

    def add(self, kind, detail, tin=0, tout=0):
        self.tokens_in += tin
        self.tokens_out += tout
        self.steps.append((kind, detail))

    @property
    def cost(self):
        return rupees(self.tokens_in, self.tokens_out)


SMALL_TALK = re.compile(r"^\s*(hi|hello|hey|thanks|thank you|ok|good morning|bye)\b[\s!.?]*$", re.I)
OFFICE = re.compile(r"\b(canteen|shuttle|parking|office|lunch|meal|kakkanad|technopark|vyttila|holiday list)\b", re.I)


def route(question):
    """Which source? 'none' = no search needed; 'guides' = office guides; 'policies' = everything else."""
    if SMALL_TALK.match(question):
        return "none"
    return "guides" if OFFICE.search(question) else "policies"


CITIES = ["bengaluru", "mumbai", "delhi", "kochi", "coimbatore", "pune", "chennai", "hyderabad", "mysuru", "madurai"]
DAYS = re.compile(r"(?i)(\d+)\s*(?:full\s*)?days?")


def calc_daily_allowance(text_of_policy, city, full_days, half_days=0):
    """Read the DA for the city's class from the policy table, then do the maths in code."""
    classes = {"Metro": ["bengaluru", "mumbai", "delhi"], "Tier 2": ["kochi", "coimbatore", "pune"]}
    cls = next((k for k, v in classes.items() if city.lower() in v), "Tier 3")
    m = re.search(rf"\|\s*{cls}\s*\|[^|]*\|\s*Rs ([\d,]+)\s*\|", text_of_policy)
    rate = int(m.group(1).replace(",", ""))
    total = full_days * rate + half_days * rate // 2
    return cls, rate, total


class Agent:
    def __init__(self, retriever, embedder, reranker, user=None, max_steps=6, budget_rs=0.50):
        self.r, self.emb, self.rr, self.user = retriever, embedder, reranker, user
        self.max_steps, self.budget = max_steps, budget_rs

    def search_tool(self, query, filters, trace):
        """THE TOOL. Counted as one step; its input and output tokens count toward the budget."""
        hits = self.r.search(query, mode="hybrid", k=3, filters=filters, user=self.user, rerank=self.rr)
        trace.add("search", f"{query!r} {filters} -> " + ", ".join(f"{h['doc']} s{h['section_no']}" for h in hits),
                  tin=est_tokens(query) + sum(est_tokens(h["text"]) for h in hits), tout=20)
        return hits

    def over_limits(self, trace):
        searches = sum(1 for k, _ in trace.steps if k == "search")
        if searches >= self.max_steps:
            return f"step limit ({self.max_steps} searches)"
        if trace.cost >= self.budget:
            return f"budget (Rs {self.budget:.3f})"
        return None

    def run(self, question):
        trace = Trace()
        where = route(question)
        trace.add("route", where, tin=est_tokens(question) + 60, tout=5)
        if where == "none":
            return "Hello! Ask me about HR policies, travel claims or the office.", [], trace
        filters, problem = extract_filters(question)          # the M6.06 step: question -> checked filters
        trace.add("filters", filters if not problem else f"{filters} ({problem})", tin=est_tokens(question) + 90, tout=15)
        if where == "guides":
            filters["type"] = "guide"
        q0 = translate(question) if looks_manglish(question) else question
        if q0 != question:
            trace.add("translate", q0, tin=est_tokens(question) + 40, tout=est_tokens(q0))
        parts = split(q0)
        trace.add("plan", parts, tin=est_tokens(q0) + 80, tout=sum(est_tokens(p) for p in parts))
        answers, notes = [], []
        for part in parts:
            tries = [part] + multi_query(part)[1:] + [hyde(part)]     # rewrites to try if the evidence is weak
            got = None
            for attempt in tries:
                stop = self.over_limits(trace)
                if stop:
                    notes.append(f"stopped: {stop}")
                    break
                hits = self.search_tool(attempt, filters, trace)
                if not weak_evidence(part, hits):
                    got = hits
                    trace.add("decide", f"enough evidence for {part!r}")
                    break
                trace.add("decide", f"weak evidence for {part!r}: rewrite and search again")
            if got is None:
                answers.append((part, None))
                continue
            city = next((c for c in CITIES if c in part.lower()), None)
            days = DAYS.search(part)
            if city and days and re.search(r"(?i)\bDA\b|daily allowance", part):
                travel = next(c for c in got if c["doc"].startswith("travel") and c["section_no"] == 2)
                half = 1 if re.search(r"(?i)half", part) else 0
                cls, rate, total = calc_daily_allowance(travel["text"], city, int(days.group(1)), half)
                trace.add("calculate", f"{days.group(1)} x Rs {rate:,} + {half} x Rs {rate // 2:,} = Rs {total:,} (in code)")
                answers.append((part, {"answer": f"{city.title()} is a {cls} city: Rs {rate:,} a full day"
                                                 + (f" and Rs {rate // 2:,} for the half day" if half else "")
                                                 + f", so Rs {total:,} in all [1].",
                                       "sources": [label(travel)], "claims": [], "refused": False}))
            else:
                res = cited_answer(part, got, self.emb, max_sentences=2)
                trace.add("answer", res["answer"][:60] + "...", tin=sum(est_tokens(h["text"]) for h in got) + 120,
                          tout=est_tokens(res["answer"]))
                answers.append((part, res))
        return self.compose(answers, notes), answers, trace

    @staticmethod
    def compose(answers, notes):
        lines, sources = [], []
        for part, res in answers:
            if res is None or res["refused"]:
                lines.append(f"- {part}: {REFUSE}")
                continue
            mapping = {}
            for i, s in enumerate(res["sources"], 1):          # renumber citations across parts
                if s not in sources:
                    sources.append(s)
                mapping[i] = sources.index(s) + 1
            text = re.sub(r"\[(\d+)\]", lambda m: f"[{mapping.get(int(m.group(1)), m.group(1))}]", res["answer"])
            lines.append(text if len(answers) == 1 else f"- {part}: {text}")
        out = "\n".join(lines + [f"({n})" for n in notes])
        if sources:
            out += "\nSources:\n" + "\n".join(f"  [{i}] {s}" for i, s in enumerate(sources, 1))
        return out
