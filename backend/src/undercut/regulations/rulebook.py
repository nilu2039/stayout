"""Read the newest stored issue per reference. No historical issue inference."""

import hashlib
import re

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from undercut import answer
from undercut.decisions import explorer
from undercut.decisions.header import CITATION, citations
from undercut.models import RegulationChunk as Rule


def resolve(db: Session, ref: str) -> Rule | None:
    normalized = re.sub(r"(?<=\d)\(([a-z])\)(?:\([ivx]+\))?$", r"\1", ref.strip())
    if (match := CITATION.fullmatch(normalized)) and match["appendix"]:
        normalized = citations(normalized)[0]
    return explorer.articles(db, [normalized])[0][1]


def browse(db: Session, section: str, q: str, page: int) -> tuple[int, list[Rule]]:
    latest = select(func.max(Rule.issue)).where(Rule.section == section).scalar_subquery()
    query = select(Rule).where(Rule.section == section, Rule.issue == latest)
    if q:
        query = query.where(
            or_(
                *(field.icontains(q, autoescape=True) for field in (Rule.ref, Rule.title, Rule.part, Rule.text))
            )
        )
    # Sort numeric components as numbers (PG.9 before PG.10), independent of ingest order.
    refs = sorted(
        db.scalars(query.with_only_columns(Rule.ref)),
        key=lambda ref: re.sub(r"\d+", lambda m: m[0].zfill(10), ref),
    )
    selected = refs[(page - 1) * 25 : page * 25]
    rows = {r.ref: r for r in db.scalars(query.where(Rule.ref.in_(selected)))}
    return len(refs), [rows[ref] for ref in selected]


def cache_key(rule: Rule) -> str:
    source = f"{rule.doc_type}|{rule.ref}|{rule.issue}|{rule.text}"
    return "rule:v1:" + hashlib.sha256(source.encode()).hexdigest()


def explain(rule: Rule) -> str:
    result = answer.llm(reasoning_effort="low").invoke(
        [
            (
                "system",
                "Explain this FIA excerpt to a new racing fan in plain English, in up to three short "
                "sentences as plain text. Use this excerpt alone. Preserve conditions, exceptions and limits. "
                "Guidelines are non-binding. If context is missing, say so. Never infer a verdict.",
            ),
            ("user", f"{rule.doc_type} {rule.ref} — {rule.title or ''}\n{rule.text}"),
        ]
    )
    return result.text.strip()
