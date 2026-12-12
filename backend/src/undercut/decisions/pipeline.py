"""Load downloaded stewards' documents into the `decisions` table.

Reads the scraper's manifest, keeps only real decisions (`header.is_decision`), and replaces
rows by source URL, so re-runs are safe. Driver, offence and penalty fields stay empty: they
come from LLM extraction in a later step.
"""

from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any

from sqlalchemy import delete, insert, or_, select, update
from sqlalchemy.orm import Session

from undercut.config import Settings, get_settings
from undercut.db import get_engine
from undercut.decisions.header import (
    TITLE_CAR,
    Body,
    citations,
    is_decision,
    listed_drivers,
    parse_body,
    parse_header,
)
from undercut.models import Decision
from undercut.parsing.pdf import open_pdf, page_text, pages, to_markdown

log = logging.getLogger(__name__)


def _plain_text(path: Path) -> str:
    with open_pdf(path) as doc:
        return "\n".join(page_text(p) for p in pages(doc))


def _cited(body: Body) -> list[str]:
    return citations("\n".join(filter(None, [body.infringement, body.decision, body.reason])))


def refresh_citations(season: int, *, dry_run: bool) -> list[str]:
    """Reparse only citation fields from source PDFs, without replacing decision rows."""
    root = get_settings().data_dir
    changed: list[str] = []
    with Session(get_engine()) as session, session.begin():
        rows = session.execute(
            select(Decision.id, Decision.ref, Decision.source_pdf, Decision.articles_cited).where(
                Decision.season == season
            )
        )
        for decision_id, ref, source, previous in rows:
            cited = _cited(parse_body(_plain_text(root / source)))
            if set(cited) == set(previous or []):
                continue
            changed.append(ref)
            if not dry_run:
                session.execute(
                    update(Decision).where(Decision.id == decision_id).values(articles_cited=cited or None)
                )
    return changed


def _row(entry: dict[str, Any], settings: Settings) -> dict[str, Any] | None:
    path = settings.decisions_dir / entry["filename"]
    text = _plain_text(path)
    header, body = parse_header(text), parse_body(text)
    if header is None or not is_decision(header, body, entry["title"]):
        return None
    cited = _cited(body)
    full_text = to_markdown(path)
    return {
        "season": entry["season"],
        "doc_number": header.doc_number or entry["doc_number"],
        "event": entry["event"],
        "session": body.session,
        "driver": body.driver,
        "car_number": body.car_number,
        "team": body.team,
        "drivers": [body.driver] if body.driver else listed_drivers(full_text),
        "date": header.date,
        "time": header.time,
        "addressed_to": header.to or None,
        "title": header.title or entry["title"],
        "articles_cited": cited or None,
        "decision_text": body.decision,
        "reason_text": body.reason,
        "full_text": full_text,
        "source_url": entry["url"],
        "source_pdf": str(path.relative_to(settings.data_dir)),
        "fetched_at": datetime.fromisoformat(entry["fetched_at"]),
    }


def fill_title_drivers(rows: list[dict[str, Any]]) -> None:
    """Drivers for decisions with no driver line or table but one car in the title ("Car 30 - Permission to
    start"), from the season's other decisions for that car."""
    by_car = {r["car_number"]: r["driver"] for r in rows if r["driver"]}
    for r in rows:
        if not r["drivers"] and (car := TITLE_CAR.search(r["title"])) and int(car[1]) in by_car:
            r["drivers"] = [by_car[int(car[1])]]


def ingest(season: int = 2026, settings: Settings | None = None) -> dict[str, int]:
    settings = settings or get_settings()
    manifest = settings.decisions_dir / "manifest.jsonl"
    entries = [json.loads(line) for line in manifest.read_text().splitlines() if line.strip()]
    entries = [e for e in entries if e["season"] == season]

    rows = [r for e in entries if (r := _row(e, settings)) is not None]
    fill_title_drivers(rows)
    with Session(get_engine()) as session, session.begin():
        for r in rows:
            # A reissued document keeps its number under a new URL: replace either match.
            session.execute(
                delete(Decision).where(
                    or_(
                        Decision.source_url == r["source_url"],
                        (Decision.season == r["season"])
                        & (Decision.event == r["event"])
                        & (Decision.doc_number == r["doc_number"]),
                    )
                )
            )
        if rows:
            session.execute(insert(Decision), rows)
    log.info("season %d: %d documents, %d decisions", season, len(entries), len(rows))
    return {"documents": len(entries), "decisions": len(rows)}
