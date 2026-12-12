from datetime import UTC, datetime
from typing import Any

from undercut.decisions.pipeline import pending_entries, resolve_reviews


def test_only_latest_changed_version_is_pending():
    stamp = datetime(2026, 12, 1, tzinfo=UTC)
    original: dict[str, Any] = dict(
        url="a", event="Monaco", doc_number=1, sha256="a", fetched_at=stamp.isoformat()
    )
    stored = [dict(source_url="a", event="Monaco", doc_number=1, fetched_at=stamp)]
    copy = dict(original, fetched_at="2026-12-02T00:00:00+00:00")
    revision = dict(copy, sha256="b")
    reissue = dict(revision, url="b", fetched_at="2026-12-03T00:00:00+00:00")
    assert pending_entries([original, copy], stored) == []
    assert pending_entries([original, revision], stored) == [revision]
    assert pending_entries([original, revision, reissue], stored) == [reissue]
    assert pending_entries([original, revision, reissue], []) == [reissue]


def test_petition_driver_from_reviewed_documents_only():
    source: dict[str, Any] = dict(
        event="Monaco", doc_number=73, car_number=10, driver="Pierre Gasly", team="Alpine"
    )
    review: dict[str, Any] = dict(event="Monaco", doc_number=98, reviewed=[73, 75], team="Alpine", drivers=[])
    resolve_reviews([review], [source, dict(source, doc_number=75)])
    assert review["driver"] == "Pierre Gasly" and review["drivers"] == ["Pierre Gasly"]
    assert review["car_number"] == 10


def test_multiple_drivers_do_not_get_merged():
    original: dict[str, Any] = dict(
        event="Monaco", doc_number=73, car_number=10, driver="Pierre Gasly", team="Alpine"
    )
    review: dict[str, Any] = dict(event="Monaco", doc_number=98, reviewed=[73, 75], team="Alpine", drivers=[])
    resolve_reviews([review], [original, dict(original, doc_number=75, driver="Another Driver")])
    assert review["drivers"] == []


def test_review_admissibility_is_administrative():
    from undercut.decisions.extract import extract

    result = extract("Decision - Alpine Right of Review", "Decision 1: The petition is admissible.", "")
    assert result.outcome == result.offence_type == "administrative"
    assert result.penalty_type == "none"


def test_real_review_pdfs_when_archived():
    import pytest

    from undercut.config import get_settings
    from undercut.decisions.pipeline import parse_decision
    from undercut.decisions.scraper import load_manifest, manifest_path

    settings = get_settings()
    entries = {
        (r["event"], r["doc_number"]): r
        for r in load_manifest(manifest_path(settings)).values()
        if r["season"] == 2026
    }
    expected: dict[tuple[str, int], tuple[list[int], str, str]] = {
        ("Abu Dhabi Grand Prix", 67): ([62], "ISC 14.1.1", "Decision 2:"),
        ("Monaco Grand Prix", 98): ([73, 75], "ISC 14.4.1", "Decision 4:"),
        ("Monaco Grand Prix", 99): ([73, 75], "ISC 14.4.3", "DECISION 4"),
        ("Monaco Grand Prix", 105): ([], "ISC 14.4.3", "DECIDE that"),
    }
    if not expected.keys() <= entries.keys():
        pytest.skip("2026 petition PDFs not archived")
    for key, (refs, citation, verdict) in expected.items():
        row = parse_decision(entries[key], settings)
        assert row and row["reviewed"] == refs
        assert citation in row["articles_cited"] and verdict in row["decision_text"]
        assert row["reason_text"] and "Garry Connelly" not in row["reason_text"]
