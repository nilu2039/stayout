"""International Sporting Code chunking: synthetic lines, then the real PDF (skipped when not on disk)."""

from pathlib import Path

import pytest

from undercut.config import get_settings
from undercut.regulations.sporting_code import chunk, sporting_code

LINES = [
    (1, "Contents", True),  # before Article 1: dropped
    (2, "ARTICLE 13 PROTESTS", True),
    (2, "13.11 Moreover, if it is proved that the protester has", True),
    (2, "acted in bad faith.", False),
    (2, "ARTICLE 14 RIGHT OF REVIEW", True),
    (2, "14.1.1 If a significant and relevant new element is", True),
    (2, "discovered, the stewards may re-examine their decision by:", False),
    (3, "14.1.1.a either one of the parties concerned, or", True),
    (3, "14.2 A review has no suspensive effect.", True),
    (3, "ARTICLE 15 APPEALS", True),
    (3, "ARTICLE 15.1NATIONAL COURT OF", True),
    (3, "APPEAL", True),
    (3, "Each ASN shall have a court.", False),
    (3, "2.4.4 and 2.4.5)", True),  # a table cell quoting another part: text, not a paragraph
    (3, "15.1.1 The court hears appeals.", True),
]


def test_chunk_paragraphs_items_and_headings() -> None:
    by = {c.article: c for c in chunk(LINES)}
    assert list(by) == ["ISC 13.11", "ISC 14.1.1", "ISC 14.2", "ISC 15.1", "ISC 15.1.1"]
    assert by["ISC 14.1.1"].text == (
        "14.1.1 If a significant and relevant new element is discovered, the stewards may re-examine their"
        " decision by:\n14.1.1.a either one of the parties concerned, or"
    )
    assert (by["ISC 14.1.1"].parent_article, by["ISC 14.1.1"].pages) == ("ISC 14.1", [2, 3])
    assert by["ISC 14.2"].parent_article == "ISC 14"
    assert by["ISC 15.1"].title == "NATIONAL COURT OF APPEAL"
    assert by["ISC 15.1"].text == "Each ASN shall have a court.\n2.4.4 and 2.4.5)"
    assert by["ISC 15.1.1"].part == "ARTICLE 15: APPEALS"


def test_real_sporting_code() -> None:
    pdfs = sorted((get_settings().raw_dir / "isc").glob("*.pdf"))
    if not pdfs:
        pytest.skip("International Sporting Code PDF not on disk")
    code = sporting_code(Path(pdfs[-1]))
    by = {c.article: c for c in code.chunks}
    assert len(by) == len(code.chunks)  # no paragraph read twice (tables quote numbers)
    assert [a for a in by if a.startswith("ISC 14.")] == [
        *(f"ISC 14.1.{n}" for n in range(1, 6)),
        "ISC 14.2",
        "ISC 14.3",
        *(f"ISC 14.4.{n}" for n in range(1, 4)),
        "ISC 14.5",
        "ISC 14.6",
    ]
    assert "significant and relevant new element" in by["ISC 14.1.1"].text
    assert by["ISC 14.1.1"].part == "ARTICLE 14: RIGHT OF REVIEW"
    assert "12.2.1.l" in by["ISC 12.2.1"].text  # items stay in their paragraph
    assert len({c.part for c in code.chunks}) == 19
