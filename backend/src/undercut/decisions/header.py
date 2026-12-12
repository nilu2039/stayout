"""Read a stewards' document's header and body fields from its plain text. Hand-written.

Page 1 is a list of label lines, each followed by its value on the next line(s):

    From / The Stewards / To / The Team Manager, / Oracle Red Bull Racing /
    Document / 64 / Date / 21 November 2026 / Time / 23:57 / [Title / ...]

Decisions then carry a body block with the same layout: No / Driver, Competitor, Time,
Session, Fact, Infringement (value on the same line), Decision, Reason.

"From: The Stewards" alone does not identify a decision: classifications, grids, the
entry list and the timetable are also from the stewards. See `is_decision`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime, time

HEADER_LABELS = ("From", "To", "Document", "Date", "Time", "Title")
BODY_LABELS = ("No / Driver", "Competitor", "Time", "Session", "Fact", "Infringement", "Decision", "Reason")
LABEL_ALIASES = {"Reasons": "Reason"}
# Appeal boilerplate and the stewards' names close the last section, whichever it is.
SECTION_END = re.compile(r"^(Note|Competitors are reminded|Decisions of the Stewards are taken)\b")
# FIA titles have typos and stray brackets: "Infringment - Car 14 - ...", "(Infringement - ...".
DECISION_TITLE = re.compile(
    r"^(?!.*\bsummons\b)(?:\W*(?:Decision|Offence|Infr\w*)\b|.*\binfringement\b|"
    r".*\bRight of Review Deposit Return\b)",
    re.I,
)
# "No / Driver" value: "6 - Isack Hadjar" (FIA sometimes writes "06").
DRIVER = re.compile(r"^(\d+)\s*[-–]\s*(.+)$")


def normalise(text: str) -> list[str]:
    """Plain-text lines with non-breaking spaces made ordinary and blank lines dropped."""
    return [ln for ln in (" ".join(raw.replace("\xa0", " ").split()) for raw in text.splitlines()) if ln]


@dataclass
class Header:
    sender: str  # "From"
    to: list[str]  # teams / recipients
    doc_number: int | None
    date: date | None
    time: time | None
    title: str | None


@dataclass
class Body:
    car_number: int | None
    driver: str | None
    team: str | None  # "Competitor"
    session: str | None
    fact: str | None
    infringement: str | None
    decision: str | None
    reason: str | None


def _value(lines: list[str], i: int, stop: tuple[str, ...]) -> tuple[list[str], int]:
    """Value lines after the label at index i, up to the next label in `stop`."""
    out: list[str] = []
    j = i + 1
    while j < len(lines) and lines[j] not in stop:
        out.append(lines[j])
        j += 1
    return out, j


def parse_header(text: str) -> Header | None:
    lines = normalise(text)
    if "From" not in lines:
        return None
    # Two-column petition headers can put the recipient between the date and time.
    if "To" in lines and "Date" in lines:
        k = lines.index("Date")
        if k >= 2 and lines[k - 2 : k] == ["To", "The Team Manager"] and lines[k + 3 : k + 4] == ["Time"]:
            lines.insert(k, lines.pop(k + 2))
    i = lines.index("From")
    fields: dict[str, list[str]] = {}
    while i < len(lines) and lines[i] in HEADER_LABELS and lines[i] not in fields:
        label = lines[i]
        value, j = _value(lines, i, HEADER_LABELS)
        if label != "To":  # single-line fields: what follows the first line is body text
            value, j = value[:1], i + 2
        fields[label] = value
        i = j
    first = {k: v[0] for k, v in fields.items() if v}
    to_lines = fields.get("To", [])
    if to_lines and to_lines[0].lower().startswith("the team manager"):
        to = [" ".join(to_lines[1:])] if len(to_lines) > 1 else []
    else:
        to = [t.strip() for t in ", ".join(to_lines).split(",") if t.strip()]
    doc = first.get("Document", "")
    return Header(
        sender=first.get("From", ""),
        to=to,
        doc_number=int(doc) if doc.isdigit() else None,
        date=_date(first.get("Date")),
        time=_time(first.get("Time")),
        title=first.get("Title"),
    )


def _date(value: str | None) -> date | None:
    try:
        return datetime.strptime(value, "%d %B %Y").date() if value else None
    except ValueError:
        return None


def _time(value: str | None) -> time | None:
    try:
        return datetime.strptime(value, "%H:%M").time() if value else None
    except ValueError:
        return None


def parse_body(text: str) -> Body:
    lines = normalise(text)
    if re.search(r"\bpetitions?\b", text, re.I):
        if review := _petition(lines):
            return review
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for raw in lines:
        ln = LABEL_ALIASES.get(raw, raw)
        if ln in BODY_LABELS and ln not in sections:
            current = ln
            sections[current] = []
        elif ln.startswith("Infringement ") and "Infringement" not in sections:
            current = "Infringement"
            sections[current] = [ln.removeprefix("Infringement ")]
        elif current and SECTION_END.match(ln):
            current = None
        elif current:
            sections[current].append(ln)

    def get(label: str) -> str | None:
        return " ".join(sections[label]) or None if label in sections else None

    driver = DRIVER.match(get("No / Driver") or "")
    return Body(
        car_number=int(driver[1]) if driver else None,
        driver=driver[2] if driver else None,
        # without a driver, "Competitor" heads a multi-driver table (deleted lap times), not one team;
        # first line only: a body "Time" label after it can be missed when the header also has "Time"
        team=sections["Competitor"][0] if driver and sections.get("Competitor") else None,
        session=get("Session"),
        fact=get("Fact"),
        infringement=get("Infringement"),
        decision=get("Decision"),
        reason="\n".join(sections.get("Reason", [])) or None,
    )


def _petition(lines: list[str]) -> Body | None:
    """Reviews use inline rulings, numbered headings, or a single deposit order."""
    start = next(
        (i for i, line in enumerate(lines) if line.startswith(("Deadline:", "1. ", "DECIDE that "))), 0
    )
    decisions: list[str] = []
    reasons: list[str] = []
    target = reasons
    for line in lines[start:]:
        if line == "The Stewards" and decisions:
            # Unlabelled signatures follow the final sentence on review forms.
            while len(target) > 1 and not target[-1].endswith((".", "Sporting Code")):
                target.pop()
            break
        if re.match(r"DECISION \d+$|Decision \d+:|DECIDE that ", line):
            target = decisions
        elif line.startswith(("Reason:", "Reasons", "Deadline:", "In summary")):
            target = reasons
        elif line.startswith(
            ("Decisions of the Stewards are taken", "Competitors are reminded that they have")
        ):
            break
        target.append(line)
    if not decisions:
        return None
    return Body(None, None, None, None, None, None, "\n".join(decisions), "\n".join(reasons) or None)


# A single car in a title: "Decision - Car 30 - Permission to start".
TITLE_CAR = re.compile(r"\bCar (\d+)\b")


# A listed car in permission-to-start decisions: "1. 87 - Oliver Bearman – TGR Haas F1 Team".
LISTED_CAR = re.compile(r"^(?:\d+\.\s+)?\d+\s+-\s+(.+?)\s+–\s+\S")


def listed_drivers(markdown: str) -> list[str]:
    """Drivers a decision lists, in order, unique: the Driver column of its tables (deleted lap times, SC2-SC1
    times) or "87 - Oliver Bearman – TGR Haas F1 Team" lines (permission to start).

    Reads pymupdf4llm's Markdown tables: a header row with a "Driver" cell, then one row per entry.
    """
    found: list[str] = []
    col: int | None = None
    for ln in markdown.splitlines():
        if not ln.startswith("|"):
            col = None
            if listed := LISTED_CAR.match(ln.strip()):
                found.append(listed[1])
            continue
        cells = [c.replace("*", "").strip() for c in ln.strip().strip("|").split("|")]
        if "Driver" in cells:
            col = cells.index("Driver")
        elif col is not None and col < len(cells) and cells[col] and not cells[col].startswith("---"):
            found.append(cells[col])
    return list(dict.fromkeys(found))


def is_decision(header: Header | None, body: Body, title: str) -> bool:
    """A stewards' decision: from the stewards, and either a Decision field or a decision title.

    The title test keeps documents whose decision is an enclosed table ("Infringement - Free
    Practice 2 Deleted Lap Times") or a short notice ("Decision - Car 87 - Permission to
    start"). Summonses, classifications, grids and timetables pass neither test.
    """
    if header is None or header.sender != "The Stewards":
        return False
    return body.decision is not None or bool(DECISION_TITLE.match(title))


# Match complete citations in a single pass. Otherwise "Appendix B1.1" also yields "B1.1"
# and "Appendix H, Article 2.5.5b of the International Sporting Code" yields a main-Code hit.
_APP = r"(?i:Appendix|App\.?)\s*"
_NUMBER = r"\d+(?:\.\d+)+"
# Keep the letter in "2 d)" or "2(d)(i)", never the 'o' in "4 of the Code".
_ITEM = r"(?:\s?\(?[a-z]\b\)?)?"
CITATION = re.compile(
    rf"\b(?:"
    rf"{_APP}(?P<appendix>[A-Fa-f]\s*\d+(?:\.\d+)*)\b"
    rf"|{_APP}L,?\s*(?:Chapter|Ch\.)\s*(?P<chapter>[IVX]+),?\s*"
    rf"(?:(?:Articles?|Art\.?)\s*)?(?P<conduct>\d+{_ITEM})"
    rf"|{_APP}H,?\s*(?:Article\s*)?(?P<flag>{_NUMBER}{_ITEM})"
    rf"|Article\s+(?P<reverse_flag>{_NUMBER}{_ITEM})\s+of\s+{_APP}H\b"
    rf"|Article\s+(?P<code>{_NUMBER}\.?[a-z]?)\s+of the (?:(?:FIA )?International Sporting Code|ISC\b)"
    rf"|(?P<article>[A-F]\s?{_NUMBER}{_ITEM})"
    rf")"
)


def citations(text: str) -> list[str]:
    """Unique stored references in reading order, preserving each document's namespace."""
    text = " ".join(text.split())
    if "International Sporting Code" in text:
        text = re.sub(r"(Article \d+(?:\.\d+)+ of the )Code\b", r"\1International Sporting Code", text)
    found: list[str] = []
    for match in CITATION.finditer(text):
        if appendix := match["appendix"]:
            ref = "APPENDIX " + "".join(appendix.upper().split())
        elif conduct := match["conduct"]:
            ref = f"ISC App L Ch {match['chapter']} " + re.sub(r"[\s()]", "", conduct)
        elif flag := match["flag"] or match["reverse_flag"]:
            ref = "ISC App H " + re.sub(r"[\s()]", "", flag)
        elif code := match["code"]:
            ref = "ISC " + re.sub(r"\.(?=[a-z]?$)", "", code)
        else:
            ref = re.sub(r"[\s()]", "", match["article"])
        found.append(ref)
    return list(dict.fromkeys(found))
