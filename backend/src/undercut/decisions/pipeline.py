"""Load downloaded stewards' documents into the `decisions` table.

The append-only manifest maps each download timestamp to a PDF digest. Only new
or revised decisions need parsing, extraction, embedding and replay matching.
"""

from __future__ import annotations

import json
import logging
import re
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


def parse_decision(entry: dict[str, Any], settings: Settings) -> dict[str, Any] | None:
    path = settings.decisions_dir / entry["filename"]
    text = _plain_text(path)
    header, body = parse_header(text), parse_body(text)
    if header is None or not is_decision(header, body, entry["title"]):
        return None
    cited = _cited(body)
    full_text = to_markdown(path)
    reviewed: list[int] = []
    if (
        body.decision
        and re.match(r"Decision \d+", body.decision, re.I)
        and re.search(r"\bpetitions?\b", text, re.I)
    ):
        # The first reference identifies the original ruling(s), before hearing summonses.
        match = re.search(
            r"\bDocuments?\s+(?:no\.\s+)?(\d+)(?:\s+and\s+(\d+))?",
            " ".join(text.split("Time", 1)[-1].split()),
            re.I,
        )
        if match:
            reviewed = [int(n) for n in match.groups() if n]
        if len(header.to) == 1:
            body.team = header.to[0]
    return {
        "reviewed": reviewed,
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


def resolve_reviews(rows: list[dict[str, Any]], sources: list[dict[str, Any]]) -> None:
    """Only attribute a review when every original ruling identifies the same driver and team."""
    documents = {(r["event"], r["doc_number"]): r for r in sources}
    for row in rows:
        refs = row.pop("reviewed", [])
        if not refs:
            continue
        originals = [documents.get((row["event"], n)) for n in refs]
        if any(not r or not r["driver"] or r["team"] != row["team"] for r in originals):
            continue
        drivers = {(r["driver"], r["car_number"]) for r in originals if r}
        if len(drivers) == 1:
            row["driver"], row["car_number"] = drivers.pop()
            row["drivers"] = [row["driver"]]


def pending_entries(entries: list[dict[str, Any]], stored: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Choose the latest download per document, including reissues under new URLs."""
    hashes: dict[tuple[str, datetime], str] = {}
    latest: dict[tuple[str, int | str], dict[str, Any]] = {}
    for entry in sorted(entries, key=lambda e: datetime.fromisoformat(e["fetched_at"])):
        hashes[entry["url"], datetime.fromisoformat(entry["fetched_at"])] = entry["sha256"]
        latest[entry["event"], entry["doc_number"] or entry["url"]] = entry
    by_url = {r["source_url"]: r for r in stored}
    by_number = {(r["event"], r["doc_number"]): r for r in stored}
    pending: list[dict[str, Any]] = []
    for entry in latest.values():
        old = by_url.get(entry["url"]) or by_number.get((entry["event"], entry["doc_number"]))
        if old:
            if datetime.fromisoformat(entry["fetched_at"]) < old["fetched_at"]:
                continue
            if hashes.get((old["source_url"], old["fetched_at"])) == entry["sha256"]:
                continue
        pending.append(entry)
    return pending


def ingest(season: int = 2026, settings: Settings | None = None) -> dict[str, int]:
    settings = settings or get_settings()
    manifest = settings.decisions_dir / "manifest.jsonl"
    entries = [json.loads(line) for line in manifest.read_text().splitlines() if line.strip()]
    entries = [e for e in entries if e["season"] == season]

    with Session(get_engine()) as session, session.begin():
        stored = [
            dict(r)
            for r in session.execute(
                select(
                    Decision.source_url,
                    Decision.event,
                    Decision.doc_number,
                    Decision.fetched_at,
                    Decision.driver,
                    Decision.car_number,
                    Decision.team,
                    Decision.drivers,
                    Decision.title,
                ).where(Decision.season == season)
            ).mappings()
        ]
        pending = pending_entries(entries, stored)
        rows = [r for e in pending if (r := parse_decision(e, settings)) is not None]
        sources = stored + rows
        resolve_reviews(rows, sources)
        fill_title_drivers(sources)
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
    log.info("season %d: %d documents, %d new or revised decisions", season, len(entries), len(rows))
    return {"documents": len(entries), "decisions": len(rows)}
