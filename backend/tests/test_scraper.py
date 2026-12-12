"""Scraper parsing tests. HTML snippets mirror fia.com markup as of Nov 2026."""

from pathlib import Path
from typing import Any

from undercut.decisions.scraper import (
    find_f1_url,
    find_season_url,
    load_manifest,
    parse_ajax_event,
    parse_event_list,
    retry_after,
)

LISTING = """
<select><option value="0">Season</option>
<option value="/documents/champions/formula-1/season/season-2026-2072">SEASON 2026</option>
<option value="/documents/champions/formula-1/season/season-2025-2071">SEASON 2025</option></select>
"""

SEASON = """
<select><option value="0">Championship</option>
<option value="/documents/champions/formula-1/season/season-2026-2072/championships/formula-2-championship-44">Formula 2 Championship</option>
<option value="/documents/champions/formula-1/season/season-2026-2072/championships/fia-formula-one-world-championship-14">FIA Formula One World Championship</option></select>
<ul class="event-wrapper">
 <li><div class="event-title active">Qatar Grand Prix</div>
  <ul class="document-type-wrapper open data-id-60317"><li><ul class="document-row-wrapper">
   <li class="document-row key-48">
    <a download href="/system/files/decision-document/2026_qatar_grand_prix_-_infringement_-_car_18_-_unsafe_act.pdf">
     <div class="title">Doc 48 - Infringement - Car 18 - Unsafe act</div>
     <div class="published">Published on <span class="date-display-single">29.11.26 19:47</span> CET</div>
    </a></li>
  </ul></li></ul></li>
 <li><a class="event-title data-id-60316 use-ajax" href="/decision-document-list/nojs/60316">
      Las Vegas Grand Prix </a>
  <ul class="document-type-wrapper data-id-60316"></ul></li>
</ul>
"""

AJAX: list[dict[str, Any]] = [
    {"command": "settings", "settings": {}},
    {"command": "insert", "selector": ".event-title.data-id-60316", "data": "<div>Las Vegas</div>"},
    {
        "command": "insert",
        "data": '<ul><li><a href="/system/files/decision-document/2026_las_vegas_grand_prix_-_entry_list.pdf">'
        '<div class="title">Doc 10 - Entry List</div></a></li></ul>',
    },
]


def test_find_season_and_f1_urls():
    assert find_season_url(LISTING, 2026).endswith("season-2026-2072")
    assert find_f1_url(SEASON).endswith("fia-formula-one-world-championship-14")


def test_event_list_inline_and_ajax():
    events = parse_event_list(SEASON)
    assert [(name, ajax_id) for name, ajax_id, _ in events] == [
        ("Qatar Grand Prix", None),
        ("Las Vegas Grand Prix", 60316),
    ]
    (doc,) = events[0][2]
    assert doc.doc_number == 48
    assert doc.title == "Infringement - Car 18 - Unsafe act"
    assert doc.published == "29.11.26 19:47"
    assert doc.url.startswith("https://www.fia.com/system/files/decision-document/")
    assert events[1][2] == []


def test_parse_ajax_event():
    (doc,) = parse_ajax_event(AJAX, "Las Vegas Grand Prix")
    assert (doc.doc_number, doc.title, doc.event) == (10, "Entry List", "Las Vegas Grand Prix")


def test_load_manifest_skips_blank_lines(tmp_path: Path):
    p = tmp_path / "manifest.jsonl"
    p.write_text('{"url": "a"}\n\n{"url": "b"}\n')
    assert set(load_manifest(p)) == {"a", "b"}
    assert load_manifest(tmp_path / "missing.jsonl") == {}


def test_retry_after():
    assert retry_after("120") == 120.0
    assert retry_after(None) == 60.0
    assert retry_after("Wed, 21 Oct 2026 07:28:00 GMT") == 60.0  # HTTP-date form: fall back


def test_event_pdf_discovery_is_independent_of_fia_directory():
    html = """
    <a href="/system/files/documents/review.PDF?v=1"><div class="title">DOC 67 - Decision - Review</div></a>
    <a href="https://www.fia.com/other/ruling.pdf"><div class="title">Doc 68 - Decision</div></a>
    <a href="https://example.org/unrelated.pdf"><div class="title">Doc 69 - Decision</div></a>
    <a href="/other/page"><div class="title">Doc 70 - Decision</div></a>
    <a href="/unrelated.pdf">Navigation</a>
    """
    docs = parse_ajax_event([{"command": "insert", "data": html}], "Abu Dhabi")
    assert [doc.doc_number for doc in docs] == [67, 68]


def test_republished_pdf_preserves_previous_copy(tmp_path: Path):
    from unittest.mock import patch

    import httpx

    from undercut.config import Settings
    from undercut.decisions import scraper

    settings = Settings(data_dir=tmp_path)
    link = scraper.DocLink("https://www.fia.com/docs/order.pdf", "Monaco", 1, "Decision", "12:00")
    with (
        patch.object(scraper, "collect_links", return_value=[link]),
        patch.object(scraper, "PoliteClient") as client,
    ):
        get = client.return_value.get
        get.return_value = httpx.Response(200, content=b"%PDF first")
        (first,) = scraper.scrape(2026, settings=settings)
        assert not scraper.scrape(2026, settings=settings)
        assert get.call_count == 1
        link.published = "12:30"
        get.return_value = httpx.Response(200, content=b"%PDF revised")
        (second,) = scraper.scrape(2026, settings=settings)
        assert (settings.decisions_dir / first.filename).read_bytes() == b"%PDF first"
        assert (settings.decisions_dir / second.filename).read_bytes() == b"%PDF revised"
        assert not scraper.scrape(2026, settings=settings, recheck=True)
        get.return_value = httpx.Response(200, content=b"%PDF silent change")
        (third,) = scraper.scrape(2026, settings=settings, recheck=True)
        assert third.sha256 != second.sha256
