"""Answer a question from retrieved FIA documents, citing document refs and articles.

Hybrid search finds the top documents; each becomes a context block (decisions with their
extracted offence/penalty/outcome and reasons, regulation and guideline chunks with their text).
For questions across decisions (precedent, consistency, "who got..."), a first small call maps the
question to offence categories and events, and every matching decision is added as a table from
SQL, so the answer does not depend on all of them ranking in the top K.
The model answers only from that context; citations it gives that are not in the context are
dropped (and logged), so every cited ref points at a real retrieved document.
"""

import logging
import re
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field, SecretStr
from sqlalchemy import ColumnElement, func, select
from sqlalchemy.orm import Session

from undercut.config import get_settings
from undercut.db import get_engine
from undercut.decisions.extract import OffenceType
from undercut.decisions.header import citations
from undercut.models import Decision, RegulationChunk
from undercut.search import POOL, Hit, search

MODEL = "gpt-5.4-mini"
K = 12  # documents given to the model
RULE_HITS = 3  # rule chunks added from below the top K: decisions about a driver and event can fill it
REASON_CHARS = 1500  # per decision; the extracted fields carry the essentials
CHUNK_CHARS = 2500  # per regulation/guideline chunk
MAX_TABLE_ROWS = 60  # matching decisions listed; track_limits alone has ~110

log = logging.getLogger(__name__)


class Answer(BaseModel):
    answer: str = Field(description="The answer, citing documents inline as [ref].")
    cited_docs: list[str] = Field(description="Decision refs used, e.g. '2026/Las Vegas Grand Prix/64'.")
    cited_articles: list[str] = Field(description="Article refs used, e.g. 'B5.13.2', 'PG.61', 'DSG.G'.")


class Scope(BaseModel):
    offence_types: list[OffenceType] = Field(
        description="Offence categories the question asks about across several decisions (precedent, "
        "consistency, 'who got...', 'how many', 'has anyone'). Empty for one specific incident or a rule."
    )
    events: list[str] = Field(description="Events from the list the question is limited to; empty = season.")
    drivers: list[str] = Field(
        description="Drivers from the list whose decisions the question asks about across several decisions "
        "('all of X's penalties', 'how often was X investigated'), or the driver of the one incident when "
        "`incident` is true. Otherwise empty for one specific incident.",
    )
    incident: bool = Field(
        default=False,
        description="True when the question asks whether one specific decision (a driver's, at an event) was "
        "fair, harsh, lenient or consistent with others.",
    )


SCOPE_PROMPT = """Map a question about 2026 FIA Formula 1 stewards' decisions to filters.
offence_types: only when the question asks about a kind of offence across decisions. Examples:
"unsafe releases this season" -> unsafe_release; "skipped press duties" -> media_commitments;
"dawdling behind the safety car" -> safety_car_vsc; "extra engine parts" -> power_unit;
"behaviour or attitude" -> misconduct; "cutting a corner to keep a place" -> leaving_track_advantage.
events: names exactly as in this list (Brazil = São Paulo Grand Prix, Zandvoort = Dutch Grand Prix,
Vegas = Las Vegas Grand Prix): {events}
drivers: names exactly as in this list, only when the question asks about a driver's decisions across
the season or several events (e.g. "all Hamilton penalties" -> Lewis Hamilton): {drivers}
incident: true when the question asks whether one decision was fair or consistent ("Was Hamilton's 10 s
penalty in Vegas fair?" -> incident true, drivers Lewis Hamilton, events Las Vegas Grand Prix, offence_types
empty unless the question names the offence). The answer then compares it with that offence across drivers."""

# terms the chunks use but don't define (they are the titles of Articles B4 and B5)
GLOSSARY = """LTCS = Lap Time Classified Sessions (practice, sprint qualifying, qualifying); TTCS = Total Time
Classified Sessions (sprint, race)."""

INSTRUCTIONS = (
    """You answer questions about 2026 FIA Formula 1 stewards' decisions and regulations.

Use ONLY the documents below. Cite every fact inline with the document's ref in square brackets, e.g.
[2026/Las Vegas Grand Prix/64] or [B5.13.2]. Give penalties exactly (seconds, grid places, fine amounts,
penalty points). For precedent or consistency questions, list each relevant decision with its penalty,
milder ones (reprimands, warnings) and harsher ones included, then say plainly whether the penalties were
consistent and why they might differ (session, severity, outcome). Whenever you cite a decision, also
cite the article(s) it was decided under, from its "Articles cited" (or "articles" in the table), e.g.
[B1.8.6]. For a rule question cite the regulation article itself, not only a guideline. If the documents
don't answer the question, say so instead of guessing. Guidelines (refs starting PG. or DSG.) are
guidance, not regulations. A MATCHING DECISIONS table, when present, lists 2026 decisions of the
asked-about kind or driver: use it for consistency. When you give a number of decisions, take it from
COUNTS, which covers all matching decisions, and never count table rows yourself: the table can be cut
short. Give totals only when the question asks how many or they show how penalties were spread; don't
recite COUNTS otherwise. A multi-driver table (deleted lap times, SC2-SC1 times) is one decision naming
several drivers. The reader never sees these documents: don't mention the table, COUNTS, the context or
"the documents provided"; say "in 2026" or "the stewards' decisions" instead. Be concise.
"""
    + GLOSSARY
)


@dataclass
class Tally:
    """Counts over every matching decision, from SQL: the table stops at MAX_TABLE_ROWS, and models miscount."""

    total: int
    in_tables: int  # multi-driver decisions (deleted lap times, SC2-SC1 times): one row, several drivers
    by_outcome: dict[str, int]
    by_penalty_type: dict[str, int]


@dataclass
class CitedDecision:
    ref: str  # "2026/Las Vegas Grand Prix/64"
    title: str | None
    url: str | None  # the FIA PDF


@dataclass
class Result:
    question: str
    answer: str
    cited_decisions: list[CitedDecision]
    cited_articles: list[str]
    hits: list[Hit]
    scope: Scope
    tally: Tally | None = None  # counts over every matching decision, when the question has a scope
    context: str = ""  # the documents the model was given (the eval checks claims against it)

    @property
    def cited_docs(self) -> list[str]:
        return [d.ref for d in self.cited_decisions]


def cited_decisions(refs: list[str]) -> list[CitedDecision]:
    """Title and FIA PDF link for each cited decision ref, in citation order."""
    query = select(Decision.ref, Decision.title, Decision.source_url).where(Decision.ref.in_(refs))
    with Session(get_engine()) as session:
        rows = {r.ref: r for r in session.execute(query)}
    return [
        CitedDecision(ref, rows[ref].title, rows[ref].source_url)
        if ref in rows
        else CitedDecision(ref, None, None)
        for ref in refs
    ]


def _structured(schema: type[BaseModel], system: str, user: str, chat: ChatOpenAI | None = None) -> object:
    model: Any = (
        chat or llm()
    )  # langchain's with_structured_output is partially typed: read via Any, check after
    return model.with_structured_output(schema).invoke([("system", system), ("user", user)])


def scope(question: str) -> Scope:
    with Session(get_engine()) as session:
        events = list(session.scalars(select(Decision.event).distinct().order_by(Decision.event)))
        name = func.unnest(Decision.drivers)
        drivers = list(session.scalars(select(name).distinct().order_by(name)))
    prompt = SCOPE_PROMPT.format(events="; ".join(events), drivers="; ".join(drivers))
    out = _structured(Scope, prompt, question)
    if not isinstance(out, Scope):
        raise TypeError(f"unexpected structured output: {type(out).__name__}")
    out.events = [e for e in out.events if e in events]  # drop names the model made up
    out.drivers = [d for d in out.drivers if d in drivers]
    return compare_incident(out)


def compare_incident(s: Scope) -> Scope:
    """A "was this penalty fair?" scope becomes the incident's offence types for every driver all season, so the
    table and counts are its precedents, not the driver's other decisions at that event (lap-time deletions)."""
    if not s.incident:
        return s
    offences: list[str] = list(s.offence_types)
    if s.drivers and s.events:
        query = (
            select(Decision.offence_type)
            .where(
                Decision.driver.in_(s.drivers),  # the incident's own decision, not tables naming the driver
                Decision.event.in_(s.events),
                Decision.offence_type.is_not(None),
                Decision.offence_type != "other",
            )
            .distinct()
        )
        with Session(get_engine()) as session:
            offences += [o for o in session.scalars(query) if o]
    return s.model_copy(update={"offence_types": list(dict.fromkeys(offences)), "drivers": [], "events": []})


def _filters(s: Scope) -> list[ColumnElement[bool]]:
    """WHERE clauses for the scoped offence types and/or drivers (and events); empty = no table.

    Drivers match `drivers`, so a driver's rows in multi-driver tables (deleted lap times) count too.
    """
    if not s.offence_types and not s.drivers:
        return []
    where: list[ColumnElement[bool]] = []
    if s.offence_types:
        where.append(Decision.offence_type.in_(s.offence_types))
    if s.drivers:
        where.append(Decision.drivers.overlap(s.drivers))
    if s.events:
        where.append(Decision.event.in_(s.events))
    return where


def matching(s: Scope) -> list[Decision]:
    """The first MAX_TABLE_ROWS matching decisions: single-driver ones first, then oldest first."""
    if not (where := _filters(s)):
        return []
    query = (
        select(Decision)
        .where(*where)
        .order_by(Decision.driver.is_(None), Decision.date.nulls_last(), Decision.event, Decision.doc_number)
        .limit(MAX_TABLE_ROWS)
    )
    with Session(get_engine()) as session:
        return list(session.scalars(query))


def tally(s: Scope) -> Tally | None:
    if not (where := _filters(s)):
        return None
    in_table = Decision.driver.is_(None)
    query = (
        select(Decision.outcome, Decision.penalty_type, in_table, func.count())
        .where(*where)
        .group_by(Decision.outcome, Decision.penalty_type, in_table)
    )
    outcomes: Counter[str] = Counter()
    penalties: Counter[str] = Counter()
    total = tables = 0
    with Session(get_engine()) as session:
        for outcome, penalty, is_table, n in session.execute(query).tuples():
            outcomes[outcome or "unknown"] += n
            penalties[penalty or "unknown"] += n
            total += n
            tables += n if is_table else 0
    return Tally(total, tables, dict(outcomes.most_common()), dict(penalties.most_common()))


def counts(t: Tally) -> str:
    def join(c: dict[str, int]) -> str:
        return ", ".join(f"{k} {n}" for k, n in c.items())

    return (
        f"COUNTS (all {t.total} matching decisions; {t.in_tables} of them are multi-driver tables"
        f" such as deleted lap times):\noutcome: {join(t.by_outcome)}\npenalty type: {join(t.by_penalty_type)}"
    )


def row_drivers(r: Decision, asked: list[str]) -> str:
    """A table row's drivers: the asked-about ones (else the first 3), then "+N" for the rest."""
    shown = [d for d in r.drivers if d in asked] or r.drivers[:3]
    more = len(r.drivers) - len(shown)
    return ", ".join(shown) + (f" +{more} others" if more else "") or "-"


def table(rows: list[Decision], asked: list[str]) -> str:
    lines = [
        f"[{r.ref}] {r.title} | drivers: {row_drivers(r, asked)} | session: {r.session or '-'}"
        f" | outcome: {r.outcome}"
        f" | penalty: {r.penalty_type} {r.penalty_value or ''}"
        + (f" | {r.penalty_points} penalty points" if r.penalty_points else "")
        + f" | articles: {', '.join(r.articles_cited or []) or '-'}"
        for r in rows
    ]
    note = (
        f" (first {MAX_TABLE_ROWS} only: single-driver decisions first)" if len(rows) == MAX_TABLE_ROWS else ""
    )
    return f"MATCHING DECISIONS{note}:\n" + "\n".join(lines)


def context(hits: list[Hit]) -> str:
    """One block per hit, in rank order."""
    refs = [h.ref for h in hits]
    with Session(get_engine()) as session:
        decisions = {d.ref: d for d in session.scalars(select(Decision).where(Decision.ref.in_(refs)))}
        chunks = {
            c.ref: c for c in session.scalars(select(RegulationChunk).where(RegulationChunk.ref.in_(refs)))
        }
    blocks: list[str] = []
    for ref in refs:
        if d := decisions.get(ref):
            points = f", {d.penalty_points} penalty points" if d.penalty_points else ""
            blocks.append(
                f"[{ref}] DECISION: {d.title}\n"
                f"Drivers: {', '.join(d.drivers) or '-'} ({d.team or '-'}); session: {d.session or '-'}\n"
                f"Offence: {d.offence_type}; outcome: {d.outcome}; penalty: {d.penalty_type}"
                f" {d.penalty_value or ''}{points}\n"
                f"Articles cited: {', '.join(d.articles_cited or []) or '-'}\n"
                f"Decision: {d.decision_text or ''}\nReasons: {(d.reason_text or d.full_text)[:REASON_CHARS]}"
            )
        elif c := chunks.get(ref):
            kind = "GUIDELINE" if c.doc_type == "guideline" else "REGULATION"
            blocks.append(f"[{ref}] {kind}: {c.title or ''}\n{c.text[:CHUNK_CHARS]}")
    return "\n\n---\n\n".join(blocks)


def normalise_citation(cited: str) -> str:
    """Article citations in our stored form: "B5.13.2(b)" / "B5.13.2a." / "ISC 12.4.1.e" -> "B5.13.2b" /
    "B5.13.2a" / "ISC 12.4.1e"."""
    parsed = citations(cited)
    if len(parsed) == 1:
        return parsed[0]
    # the Sporting Code prints items as "12.4.1.e"; decisions and our refs write "ISC 12.4.1e"
    return re.sub(r"^(ISC \d+(?:\.\d+)+)\.([a-z])$", r"\1\2", cited.strip().rstrip("."))


def keep_known(cited: list[str], known: set[str]) -> list[str]:
    """Citations (normalised) that point at a document in the context, in order, unique.

    A lettered item counts when its article was given ("B5.13.2b" when "B5.13.2" is known).
    The rest are logged and dropped.
    """
    kept: list[str] = []
    for c in map(normalise_citation, cited):
        if c in known or (c[-1:].islower() and c[:-1] in known):
            kept.append(c)
        else:
            log.warning("dropped citation not in the context: %s", c)
    return list(dict.fromkeys(kept))


def inline_refs(text: str) -> list[str]:
    """Refs cited in square brackets in the answer text: "[PG.42, PG.43] [B1.6.3a]" -> three refs."""
    return [r.strip() for group in re.findall(r"\[([^\[\]]+)\]", text) for r in re.split(r"[,;]", group)]


# $ per 1M tokens (input, output). shortcut: ignores the cached-input discount, so costs are an upper bound
PRICES = {"gpt-5.4-mini": (0.75, 4.50), "gpt-5.4": (2.50, 15.0), "gpt-5.5": (5.0, 30.0)}


def cost(model: str, input_tokens: int, output_tokens: int) -> float | None:
    """Dollar cost of the tokens; model names carry a date suffix, so match the longest known prefix."""
    known = [m for m in PRICES if model.startswith(m)]
    if not known:
        return None
    price_in, price_out = PRICES[max(known, key=len)]
    return (input_tokens * price_in + output_tokens * price_out) / 1e6


@lru_cache
def llm(model: str = MODEL, reasoning_effort: str | None = None) -> ChatOpenAI:
    key = get_settings().openai_api_key
    if not key:
        raise RuntimeError("answers need OPENAI_API_KEY in .env")
    return ChatOpenAI(model=model, api_key=SecretStr(key), reasoning_effort=reasoning_effort)


def answer_llm() -> ChatOpenAI:
    settings = get_settings()
    return llm(settings.answer_model, settings.answer_reasoning_effort)


def with_rules(ranked: list[Hit], k: int) -> list[Hit]:
    """The top k hits, then the best RULE_HITS regulation/guideline chunks below them."""
    return ranked[:k] + [h for h in ranked[k:] if h.kind != "decision"][:RULE_HITS]


def ask(question: str, k: int = K) -> Result:
    s = scope(question)
    rows = matching(s)
    t = tally(s)
    hits = with_rules(search(question, POOL), k)
    docs = context(hits)
    if rows and t:
        docs = f"{counts(t)}\n\n{table(rows, s.drivers)}\n\n---\n\n{docs}"
    out = _structured(Answer, INSTRUCTIONS, f"Documents:\n\n{docs}\n\nQuestion: {question}", answer_llm())
    if not isinstance(out, Answer):
        raise TypeError(f"unexpected structured output: {type(out).__name__}")
    # known refs: retrieved docs, the articles retrieved decisions cite, and the matching-decision rows
    known = {h.ref for h in hits} | {a for h in hits for a in h.articles} | {r.ref for r in rows}
    known |= {a for r in rows for a in r.articles_cited or []}
    # the model's lists miss some refs it cites in the text, and sometimes put articles in cited_docs;
    # decision refs are the ones with a "/"
    refs = out.cited_docs + out.cited_articles + inline_refs(out.answer)
    docs_cited = [r for r in refs if "/" in r]
    articles_cited = [r for r in refs if "/" not in r]
    return Result(
        question,
        out.answer,
        cited_decisions(keep_known(docs_cited, known)),
        keep_known(articles_cited, known),
        hits,
        s,
        t,
        docs,
    )
