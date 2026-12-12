import logging
from typing import Annotated, Literal

import openai
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session

from undercut import db
from undercut.config import get_settings
from undercut.decisions import explorer
from undercut.models import RegulationChunk
from undercut.regulations import rulebook
from undercut.server import rate_limit, spend_cap
from undercut.server.schemas import DecisionSummary, Explanation, RuleDetail, RuleEntry, RulePage

router = APIRouter(prefix="/rules", tags=["rules"])
Database = Annotated[Session, Depends(db.get_session)]
log = logging.getLogger(__name__)


@router.get("")
def browse(
    session: Database,
    section: Literal["A", "B", "C", "D", "E", "F", "ISC", "PG", "DSG"] = "B",
    q: str = Query("", max_length=120),
    page: int = Query(1, ge=1),
) -> RulePage:
    total, rows = rulebook.browse(session, section, q.strip(), page)
    return RulePage(
        total=total,
        entries=[
            RuleEntry(
                ref=r.ref, section=r.section, title=r.title, part=r.part, preview=" ".join(r.text.split())[:160]
            )
            for r in rows
        ],
    )


def lookup(session: Database, ref: str = Query(min_length=1, max_length=80)) -> RegulationChunk:
    rule = rulebook.resolve(session, ref)
    if rule is None:
        raise HTTPException(404, "article not found")
    return rule


Source = Annotated[RegulationChunk, Depends(lookup)]


@router.get("/detail")
def detail(session: Database, rule: Source) -> RuleDetail:
    return RuleDetail(
        ref=rule.ref,
        section=rule.section,
        part=rule.part,
        title=rule.title,
        issue=rule.issue,
        issue_date=rule.issue_date,
        doc_type=rule.doc_type,
        pages=rule.pages,
        text=rule.text,
        decisions=[DecisionSummary.model_validate(row) for row in explorer.citing(session, rule.ref)],
    )


@router.post("/explain")
def explain(request: Request, rule: Source, session: Database) -> Explanation:
    key = rulebook.cache_key(rule)
    session.expunge(rule)
    session.close()  # release the connection before waiting for the model
    try:
        cached = db.cache_get(key)
    except Exception:
        cached = None
    if cached:
        return Explanation(explanation=cached)
    rate_limit.enforce(request)
    spend_cap.check()
    if not get_settings().openai_api_key:
        raise HTTPException(503, "explanations unavailable")
    try:
        with spend_cap.track():
            text = rulebook.explain(rule)
    except openai.APIError as exc:
        raise HTTPException(503, "explanations unavailable") from exc
    if not text:
        raise HTTPException(503, "explanations unavailable")
    try:
        db.cache_set(key, text, get_settings().ask_cache_ttl_seconds)
    except Exception:
        log.warning("explanation cache unavailable", exc_info=True)
    return Explanation(explanation=text)
