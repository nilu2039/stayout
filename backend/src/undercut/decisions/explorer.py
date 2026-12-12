"""Read-only decision archive. Report totals and the archive share the same scope predicates."""

import re
from collections.abc import Sequence
from typing import Annotated

from pydantic import BaseModel, Field
from sqlalchemy import ColumnElement, RowMapping, case, func, select
from sqlalchemy.orm import Session

from undercut.models import Decision, RegulationChunk, Replay

FilterValue = Annotated[str, Field(min_length=1, max_length=120)]


# Administrative letters may identify the team only in the header.
_team = func.coalesce(
    Decision.team, case((func.cardinality(Decision.addressed_to) == 1, Decision.addressed_to[1]))
).label("team")


class DecisionScope(BaseModel):
    driver: list[FilterValue] = Field(default_factory=list, max_length=50)
    event: list[FilterValue] = Field(default_factory=list, max_length=50)
    offence: list[FilterValue] = Field(default_factory=list, max_length=50)

    def predicates(self) -> list[ColumnElement[bool]]:
        where: list[ColumnElement[bool]] = []
        if self.driver:
            # Includes multi-driver tables. Each document still counts only once.
            where.append(Decision.drivers.overlap(self.driver))
        if self.event:
            where.append(Decision.event.in_(self.event))
        if self.offence:
            where.append(Decision.offence_type.in_(self.offence))
        return where


class BrowseQuery(DecisionScope):
    team: FilterValue | None = None
    session: FilterValue | None = None
    penalty: FilterValue | None = None
    q: FilterValue | None = None
    page: int = Field(default=1, ge=1, le=100000)
    limit: int = Field(default=20, ge=1, le=50)

    def predicates(self) -> list[ColumnElement[bool]]:
        where = super().predicates()
        if self.team:
            where.append(_team == self.team)
        if self.session:
            where.append(Decision.session == self.session)
        if self.penalty:
            where.append(func.coalesce(Decision.penalty_type, "unknown") == self.penalty)
        if self.q:
            where.append(Decision.tsv.bool_op("@@")(func.websearch_to_tsquery("english", self.q)))
        return where


def choices(db: Session) -> dict[str, list[str]]:
    # Independent of the current filters, so a selection can always be changed.
    fields = {
        "driver": func.unnest(Decision.drivers),
        "team": _team,
        "event": Decision.event,
        "session": Decision.session,
        "offence": Decision.offence_type,
        "penalty": func.coalesce(Decision.penalty_type, "unknown"),
    }
    return {name: sorted(v for v in db.scalars(select(col).distinct()) if v) for name, col in fields.items()}


# Avoid loading embeddings, full documents and telemetry for a page of summaries.
_summaries = select(
    Decision.ref,
    Decision.title,
    Decision.date,
    Decision.event,
    Decision.doc_number,
    Decision.session,
    Decision.driver,
    Decision.drivers,
    _team,
    Decision.offence_type,
    Decision.penalty_type,
    Decision.penalty_value,
    Decision.outcome,
    Replay.id.is_not(None).label("has_replay"),
).outerjoin(Replay, Replay.decision_id == Decision.id)


def browse(db: Session, query: BrowseQuery) -> tuple[int, Sequence[RowMapping]]:
    where = query.predicates()
    total = db.scalar(select(func.count()).select_from(Decision).where(*where)) or 0
    rows = (
        db.execute(
            _summaries.where(*where)
            .order_by(
                Decision.date.desc().nulls_last(), Decision.event, Decision.doc_number.desc(), Decision.ref
            )
            .offset((query.page - 1) * query.limit)
            .limit(query.limit)
        )
        .mappings()
        .all()
    )
    return total, rows


def detail(db: Session, ref: str) -> tuple[Decision, RowMapping] | None:
    row = db.execute(_summaries.add_columns(Decision).where(Decision.ref == ref)).mappings().one_or_none()
    return (row[Decision], row) if row else None


def related(db: Session, decision: Decision) -> Sequence[RowMapping]:
    # Prefer the same offence, then similar wording using vectors already stored at ingest.
    query = _summaries.where(Decision.id != decision.id)
    if decision.offence_type and decision.offence_type != "other":
        query = query.order_by((Decision.offence_type == decision.offence_type).desc().nulls_last())
    if decision.embedding is not None:
        query = query.order_by(Decision.embedding.cosine_distance(decision.embedding).nulls_last())
    elif not decision.offence_type or decision.offence_type == "other":
        return []
    else:
        query = query.where(Decision.offence_type == decision.offence_type)
    return db.execute(query.order_by(Decision.ref).limit(3)).mappings().all()


def articles(db: Session, refs: list[str]) -> list[tuple[str, RegulationChunk | None]]:
    # ISC lettered items are stored inside the numbered paragraph. Show the actual source ref.
    parents = {ref: re.sub(r"(?<=\d)[a-z]$", "", ref) for ref in refs}
    lookup = RegulationChunk.ref.in_(set(refs) | set(parents.values()))
    # Appendix suffixes like B1.1 are archive chunk numbers. A citation to the whole
    # appendix must not be attributed to one arbitrary excerpt or to Article B1.1.
    appendices = {ref for ref in refs if re.fullmatch(r"APPENDIX [A-F]\d+", ref)}
    if appendices:
        lookup = lookup | RegulationChunk.parent_article.in_(appendices)
    chunks = list(db.scalars(select(RegulationChunk).where(lookup).order_by(RegulationChunk.issue)))
    latest = {c.ref: c for c in chunks}
    for ref in appendices:
        parts = [c for c in chunks if c.parent_article == ref and c.kind == "appendix"]
        if not parts or (ref in latest and latest[ref].issue >= parts[-1].issue):
            continue
        issue = parts[-1].issue
        parts = sorted((c for c in parts if c.issue == issue), key=lambda c: int(c.ref.rsplit(".", 1)[1]))
        first = parts[0]
        latest[ref] = RegulationChunk(
            ref=ref,
            article=ref,
            section=first.section,
            kind="appendix",
            doc_type=first.doc_type,
            issue=first.issue,
            issue_date=first.issue_date,
            source_pdf=first.source_pdf,
            part=first.part,
            title=first.title,
            text="\n".join(c.text for c in parts),
            pages=sorted({page for c in parts for page in c.pages or []}),
        )
    return [(ref, latest.get(ref) or latest.get(parent)) for ref, parent in parents.items()]


def ruling(decision: Decision) -> str | None:
    if decision.decision_text:
        return decision.decision_text
    # Administrative letters have a Markdown header table, then prose without a Decision heading.
    header = re.search(r"^\|[^\n]*\*\*Time\*\*[^\n]*\|$", decision.full_text, re.MULTILINE)
    if not header:
        return None
    body = decision.full_text[header.end() :].strip()
    return re.split(r"Competitors are reminded|^\*\*", body, maxsplit=1, flags=re.MULTILINE)[0].strip() or None


def citing(db: Session, ref: str) -> Sequence[RowMapping]:
    """Numbered articles include citations to their lettered items, never adjacent numbers."""
    refs = [ref]
    if ref[-1].isdigit():
        refs.extend(ref + letter for letter in "abcdefghijklmnopqrstuvwxyz")
    query = _summaries.where(Decision.articles_cited.bool_op("&&")(refs))
    return db.execute(query.order_by(Decision.date.desc().nulls_last(), Decision.ref)).mappings().all()
