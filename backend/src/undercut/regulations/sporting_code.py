"""Chunk the FIA International Sporting Code (section 'ISC', doc_type 'regulation').

The PDF is bilingual: French on the left, English from x ≈ 296pt; only the English column is read.
Numbers and headings are bold at the start of a line: "ARTICLE 14 RIGHT OF REVIEW" (a part),
"ARTICLE 14.1 ..." (an article; long titles wrap onto a second bold line), numbered paragraphs
"14.1.1", lettered items "14.1.1.a" and sub-items "14.1.1.a.i". One chunk per paragraph with its items,
plus one per article for any text before its first paragraph. Articles are stored as "ISC 14.1.1",
the form decisions cite.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

from undercut.parsing.pdf import open_pdf, page_lines, pages
from undercut.regulations.extract import LIGATURES
from undercut.regulations.splitter import Chunk

ENGLISH_X = 280.0  # the English column starts at x ≈ 296pt, the French at ≈ 40pt
TOP, BOTTOM = 45.0, 805.0  # running header at y ≈ 35, footer at ≈ 812
PART = re.compile(r"^ARTICLE (\d+)(?![.\d])\s*(.*)$")
ARTICLE = re.compile(r"^ARTICLE (\d+\.\d+)(?![.\d])\s*(.*)$")  # the title can wrap, or be missing
# "14.1.1", "14.2" (no heading), "14.4.3." and items "14.1.1.a" / "14.1.1.a.i", which join their paragraph
PARAGRAPH = re.compile(r"^(\d+\.\d+(?:\.\d+)?)(?:\.[a-z]+(?:\.[ivx]+)?)?\.?(?=\s|$)")
FILE_DATE = re.compile(r"(\d\d)\.(\d\d)\.(20\d\d)")


@dataclass
class _Open:
    article: str
    parent: str | None
    part: str
    title: str
    lines: list[str] = field(default_factory=list[str])
    pages: list[int] = field(default_factory=list[int])


@dataclass
class SportingCode:
    issue: int  # the version date as yyyymmdd, so later versions sort after it
    issue_date: date | None
    chunks: list[Chunk]


def english_lines(path: Path) -> list[tuple[int, str, bool]]:
    """(page, text, starts bold) for each line of the English column, in reading order."""
    out: list[tuple[int, str, bool]] = []
    with open_pdf(path) as doc:
        for pno, page in enumerate(pages(doc), start=1):
            for line in sorted(page_lines(page), key=lambda ln: (ln["bbox"][1], ln["bbox"][0])):
                x, y = line["bbox"][0], line["bbox"][1]
                spans = [s for s in line["spans"] if s.get("text", "").strip()]
                if x < ENGLISH_X or not TOP < y < BOTTOM or not spans:
                    continue
                text = spans[0].get("text", "")
                for prev, s in zip(spans, spans[1:], strict=False):
                    gap = s["bbox"][0] - prev["bbox"][2] > 1.0  # touching spans are one word split by style
                    text += (" " if gap else "") + s.get("text", "")
                text = re.sub(r"\s+", " ", text.translate(LIGATURES))
                out.append((pno, text.strip(), bool(spans[0]["flags"] & 16)))
    return out


def chunk(lines: list[tuple[int, str, bool]]) -> list[Chunk]:
    chunks: list[Chunk] = []
    cur: _Open | None = None
    part = ""
    title = ""  # the current article's title
    after_heading = False  # a bold line right after an ARTICLE heading continues its title

    def close() -> None:
        if cur and cur.lines:
            text = "\n".join(cur.lines)
            chunks.append(Chunk(cur.article, cur.parent, cur.title, text, cur.part, "article", cur.pages))

    for pno, text, bold in lines:
        if bold and (m := PART.match(text)):
            close()
            part, title, cur = f"ARTICLE {m[1]}: {m[2]}".rstrip(": "), m[2], None
            after_heading = True
            continue
        if not part:
            continue  # contents pages before Article 1
        if bold and (m := ARTICLE.match(text)):
            close()
            title = m[2]
            cur = _Open(f"ISC {m[1]}", f"ISC {m[1].split('.')[0]}", part, title)
            after_heading = True
            continue
        if bold and after_heading and not PARAGRAPH.match(text):
            title = f"{title} {text}"
            if cur:
                cur.title = title
            else:
                part = f"{part} {text}"
            continue
        after_heading = False
        if bold and (m := PARAGRAPH.match(text)) and _starts_paragraph(m[1], part, cur):
            close()
            parent = f"ISC {m[1].rsplit('.', 1)[0]}"
            cur = _Open(f"ISC {m[1]}", parent, part, title)
        if cur is None:
            continue  # text between a part heading and its first article
        # an item starts a new line; a wrapped line joins the one before it
        if PARAGRAPH.match(text) and bold or not cur.lines:
            cur.lines.append(text)
        else:
            cur.lines[-1] += " " + text
        if pno not in cur.pages:
            cur.pages.append(pno)
    close()
    return chunks


def _number(article: str) -> tuple[int, ...]:
    return tuple(int(n) for n in article.removeprefix("ISC ").split("."))


def _starts_paragraph(number: str, part: str, cur: _Open | None) -> bool:
    """A new paragraph is in the current part and after the current one: tables quote other numbers
    ("Articles 2.4.4 and 2.4.5" in the appeals table)."""
    n = _number(number)
    if str(n[0]) != part.split()[1].rstrip(":"):
        return False
    return cur is None or n > _number(cur.article)


def sporting_code(path: str | Path) -> SportingCode:
    path = Path(path)
    m = FILE_DATE.search(path.name)
    issue_date = datetime.strptime(m[0], "%d.%m.%Y").date() if m else None
    issue = int(issue_date.strftime("%Y%m%d")) if issue_date else 1
    return SportingCode(issue, issue_date, chunk(english_lines(path)))
