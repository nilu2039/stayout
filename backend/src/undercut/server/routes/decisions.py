from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from undercut.db import get_session
from undercut.decisions import explorer
from undercut.server.schemas import ArticleText, DecisionArticle, DecisionDetail, DecisionPage, DecisionSummary

router = APIRouter(prefix="/decisions", tags=["decisions"])
Database = Annotated[Session, Depends(get_session)]


@router.get("")
def decisions(db: Database, query: Annotated[explorer.BrowseQuery, Query()]) -> DecisionPage:
    """Browse matching documents, newest first. Repeated values within a field match any."""
    total, rows = explorer.browse(db, query)
    return DecisionPage(
        total=total,
        page=query.page,
        limit=query.limit,
        choices=explorer.choices(db),
        decisions=[DecisionSummary.model_validate(row) for row in rows],
    )


@router.get("/detail")
def decision(db: Database, ref: str = Query(min_length=3, max_length=200)) -> DecisionDetail:
    """The ruling, cited articles and similar incidents for one permanent FIA document ref."""
    found = explorer.detail(db, ref)
    if found is None:
        raise HTTPException(404, "decision not found")
    d, row = found
    return DecisionDetail(
        **DecisionSummary.model_validate(row).model_dump(),
        url=d.source_url,
        decision=explorer.ruling(d),
        reasons=d.reason_text,
        penalty_points=d.penalty_points,
        articles=[
            DecisionArticle(
                ref=cited, source=ArticleText.model_validate(chunk, from_attributes=True) if chunk else None
            )
            for cited, chunk in explorer.articles(db, d.articles_cited or [])
        ],
        similar=[DecisionSummary.model_validate(row) for row in explorer.related(db, d)],
    )
