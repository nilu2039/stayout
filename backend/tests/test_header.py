"""Header, body, filter and citation tests. Text layouts copied from 2026 Las Vegas GP
documents (page-1 plain text as pymupdf returns it, with non-breaking spaces)."""

from datetime import date, time

import pytest

from undercut.decisions.header import citations, is_decision, listed_drivers, parse_body, parse_header

NB = "\xa0"

DECISION_DOC64 = "\n".join(
    [
        "2026 LAS VEGAS GRAND PRIX",
        "19 - 21 November 2026",
        "From",
        f"The{NB}Stewards",
        "To",
        f"The{NB}Team{NB}Manager,",
        f"Oracle{NB}Red{NB}Bull{NB}Racing",
        "Document",
        "64",
        "Date",
        "21 November 2026",
        "Time",
        "23:57",
        "The Stewards, having received a report from the Race Director, summoned (documents 57 & 58)",
        "No / Driver",
        "6 - Isack Hadjar",
        "Competitor",
        "Oracle Red Bull Racing",
        "Time",
        "20:35",
        "Session",
        "Race",
        "Fact",
        "Driving unnecessarily slowly under Safety Car conditions.",
        "Infringement Breach of Article B 5.13.2 of the Formula One Sporting Regulations.",
        "Decision",
        "10 seconds time penalty.",
        "(10 seconds added to elapsed Race time).",
        "Reason",
        "The Stewards heard from the driver of Car 6 (Isack Hadjar).",
        "The Stewards imposed a 10 seconds time penalty.",
        "Competitors are reminded that they have the right to appeal certain decisions of the",
        "Gerd Ennser",
    ]
)

SUMMONS_DOC39 = "\n".join(
    [
        "The team representative are required to report to the Stewards at 21:20",
        "The Stewards",
        "From",
        "The Stewards",
        "To",
        "The Team Manager,",
        "Visa Cash App Racing Bulls F1 Team",
        "Document",
        "39",
        "Date",
        "20 November 2026",
        "Time",
        "20:42",
        "No / Driver",
        "41 - Arvid Lindblad",
        "Reason",
        "Alleged breach of Article B1.6.2a of the FIA F1 Regulations –Unsafe release by Car 41 at 20:29.",
    ]
)

CLASSIFICATION_DOC65 = "\n".join(
    [
        "From",
        "The Stewards",
        "To",
        "All Teams, All Officials",
        "Document",
        "65",
        "Date",
        "22 November 2026",
        "Time",
        "00:20",
        "Title",
        "Final Race Classification",
        "Description Timing Sheet",
    ]
)


def test_header_fields():
    h = parse_header(DECISION_DOC64)
    assert h is not None
    assert (h.sender, h.to, h.doc_number) == ("The Stewards", ["Oracle Red Bull Racing"], 64)
    assert (h.date, h.time, h.title) == (date(2026, 11, 21), time(23, 57), None)


def test_header_to_list_and_title():
    h = parse_header(CLASSIFICATION_DOC65)
    assert h is not None
    assert h.to == ["All Teams", "All Officials"]
    assert h.title == "Final Race Classification"


def test_body_sections_stop_at_boilerplate():
    b = parse_body(DECISION_DOC64)
    assert b.session == "Race"
    assert b.infringement == "Breach of Article B 5.13.2 of the Formula One Sporting Regulations."
    assert b.decision == "10 seconds time penalty. (10 seconds added to elapsed Race time)."
    assert (
        b.reason
        == "The Stewards heard from the driver of Car 6 (Isack Hadjar).\nThe Stewards imposed a 10 seconds time penalty."
    )


def test_driver_car_and_team():
    b = parse_body(DECISION_DOC64)
    assert (b.car_number, b.driver, b.team) == (6, "Isack Hadjar", "Oracle Red Bull Racing")


def test_multi_driver_table_has_no_driver_or_team():
    # deleted-lap-times layout: the labels head table columns, not one driver's values
    text = "No / Driver\nCompetitor\nTime of Day\nLap Time\n1 14 27 Nico Hulkenberg\nAudi Revolut F1 Team\nDecision\nDeleted."
    b = parse_body(text)
    assert (b.car_number, b.driver, b.team) == (None, None, None)


def test_listed_drivers():
    # pymupdf4llm Markdown of a deleted-lap-times table (Miami doc 89), a driver listed twice
    md = """**Fact** The F1 cars below did not use the track.

|**No.**|**Turn**|**Car**|**Driver**|**Competitor**|**Time of Day**|**Lap Time**|
|---|---|---|---|---|---|---|
|1|15|81|Oscar Piastri|McLaren Mastercard F1 Team|13:13:19|2:11.907|
|**2**|5|18|Lance Stroll|Aston Martin Aramco F1 Team|13:34:39|1:36.371|
|3|17|18|Lance Stroll|Aston Martin Aramco F1 Team|13:32:27|1:40.953|

|**From**|The Stewards|**Document**|89|
|---|---|---|---|
"""
    assert listed_drivers(md) == ["Oscar Piastri", "Lance Stroll"]
    assert listed_drivers("|**From**|The Stewards|\n|---|---|") == []


def test_listed_drivers_permission_to_start():
    md = "F1 Cars are eligible to start the Race: \n\n1. 87 - Oliver Bearman – TGR Haas F1 Team \n\n2. 18 - Lance Stroll – Aston Martin Aramco F1 Team \n"
    assert listed_drivers(md) == ["Oliver Bearman", "Lance Stroll"]
    assert listed_drivers("6 - Isack Hadjar – Oracle Red Bull Racing") == ["Isack Hadjar"]


def test_decision_without_reason_stops_at_boilerplate():
    text = "Decision\nDeletion of the lap times shown.\nNote\nCompetitors are reminded that ...\nGerd Ennser"
    assert parse_body(text).decision == "Deletion of the lap times shown."


def test_reasons_alias():
    assert (
        parse_body("Decision\nNo further action.\nReasons\nThe Stewards reviewed.").reason
        == "The Stewards reviewed."
    )


@pytest.mark.parametrize(
    "text, title, expected",
    [
        (DECISION_DOC64, "Infringement - Car 6 - Driving unnecessarily slowly", True),
        (SUMMONS_DOC39, "Summons - Car 41 - Alleged unsafe release", False),
        (CLASSIFICATION_DOC65, "Final Race Classification", False),
        # Decision enclosed as a table: no Decision field, but a decision title.
        (CLASSIFICATION_DOC65, "Infringement - Race Deleted Lap Times", True),
    ],
)
def test_is_decision(text: str, title: str, expected: bool):
    assert is_decision(parse_header(text), parse_body(text), title) is expected


def test_not_from_the_stewards():
    text = CLASSIFICATION_DOC65.replace("The Stewards", "The FIA Formula 1 Race Director")
    assert not is_decision(parse_header(text), parse_body(text), "Infringement - X")


@pytest.mark.parametrize(
    "text, expected",
    [
        ("Breach of Article B 5.13.2 of the Formula One Sporting Regulations.", ["B5.13.2"]),
        ("B1.6.3(a)(iii)", ["B1.6.3a"]),
        ("Breaches of Articles B8.2.2b (read with B8.2.3)", ["B8.2.2b", "B8.2.3"]),
        ("Breach of Appendix L, Chapter IV, Article 2 d) of the FIA ISC.", ["ISC App L Ch IV 2d"]),
        ("App. L, Ch. IV, 2(d)", ["ISC App L Ch IV 2d"]),  # Penalty Guidelines form
        ("in accordance with Article 12.4.1.e of the FIA International Sporting Code.", ["ISC 12.4.1e"]),
        ("Breach of Article 12.2.1.i of the International Sporting Code", ["ISC 12.2.1i"]),
        ("breach of Appendix H, Article 2.5.5 b) of the International Sporting Code.", ["ISC App H 2.5.5b"]),
        ("App. H, 2.5.5(e)", ["ISC App H 2.5.5e"]),  # Penalty Guidelines form
        ("breach of Appendix L, Chapter IV Art 2(d) of the FIA ISC.", ["ISC App L Ch IV 2d"]),
        ("in accordance with Article 15 of the FIA International Sporting Code", []),  # appeal boilerplate
        ("Car 44 in T17 per the F1 Regulations", []),
        ("Appendix B1.1, B1.1 and APPENDIX B1.1", ["APPENDIX B1.1", "B1.1"]),
        ("App. B 2.4 and Article B2.4(a)(i)", ["APPENDIX B2.4", "B2.4a"]),
        ("Appendix B2 or approved under Article B3.1.2", ["APPENDIX B2", "B3.1.2"]),
        ("appendix\nc3, Drawing 7 and Appendix F1.", ["APPENDIX C3", "APPENDIX F1"]),
        ("Appendix L, Chapter IV Article 4 because the car crossed the line", ["ISC App L Ch IV 4"]),
        ("Appendix B of the FIA International Sporting Code", []),
        ("Appendix L, Chapter IV Article 4 of the International Sporting Code", ["ISC App L Ch IV 4"]),
        ("Article 2.5.5 b) of Appendix H to the FIA International Sporting Code", ["ISC App H 2.5.5b"]),
        ("Appendix H, Article 2.5.5b of the FIA International Sporting Code", ["ISC App H 2.5.5b"]),
        (
            "Appendix H, Article 2.5.5 of the Code, Appendix B1 and B1.1",
            ["ISC App H 2.5.5", "APPENDIX B1", "B1.1"],
        ),
    ],
)
def test_citations(text: str, expected: list[str]):
    assert citations(text) == expected


@pytest.mark.parametrize(
    "title, expected",
    [
        ("Infringement - Car 6 - Driving unnecessarily slowly", True),
        ("Infringment - Car 14 - Pit Lane Speeding", True),  # FIA typo, Mexico City 2026
        ("(Infringement - Car 41 - Changes to PU Element (Corrected)", True),  # stray bracket
        ("Decision - Car 87 - Permission to start", True),
        ("Summons - Car 41 - Alleged unsafe release", False),
        ("Final Race Classification", False),
        ("Corrected Infringement - Car 6", True),
        ("Car 6 - Alleged Race suspension infringement", True),
        ("MGU-K Infringement, Car 30", True),
        ("Summons - Car 6 - Alleged infringement", False),
        ("Competition Notes - Decision procedures", False),
    ],
)
def test_decision_title(title: str, expected: bool):
    from undercut.decisions.header import DECISION_TITLE

    assert bool(DECISION_TITLE.match(title)) is expected


def test_petition_layout():
    text = """From
The Stewards
Document
67
To
The Team Manager
Date
12 December 2026
McLaren Mastercard F1 Team
Time
09:10
The Stewards received a petition for review of Document no. 62.
Deadline:
1. Article 14.4.2 of the FIA International Sporting Code applies.
Decision 1: The petition of review is admissible.
Reason:
2. Article 14.1.1 of the Code applies.
In summary
3. The evidence was available.
Decision 2: The petition does not
meet the standard required.
In accordance with Article 14.3 of the FIA International Sporting Code, this Decision 2 is
not appealable.
A Steward
The Stewards"""
    header = parse_header(text)
    assert header and header.to == ["McLaren Mastercard F1 Team"] and header.time == time(9, 10)
    body = parse_body(text)
    assert body.decision and "Decision 1:" in body.decision and "Decision 2:" in body.decision
    assert "not appealable." in body.decision and "A Steward" not in body.decision
    assert body.reason and "The evidence was available." in body.reason
    assert set(citations(body.reason + " " + body.decision)) == {"ISC 14.4.2", "ISC 14.1.1", "ISC 14.3"}


def test_review_orders_and_withdrawals():
    text = """1. The Stewards heard two petitions.
Evidence of compliance with Article 14.1.1 of the ISC.
DECISION 1
46. The penalty be rescinded.
DECISION 2
47. Return the deposit pursuant to Article
14.4.3 of the FIA International Sporting Code
Competitors are reminded that they have the right to appeal."""
    review = parse_body(text)
    assert review.decision and "rescinded" in review.decision and "Return the deposit" in review.decision
    assert review.reason and "Evidence" in review.reason
    assert citations(review.decision) == ["ISC 14.4.3"]
    assert citations(review.reason) == ["ISC 14.1.1"]
    withdrawal = "From\nThe Stewards\nDocument\n104\nThe team withdrew its petition."
    assert not is_decision(
        parse_header(withdrawal), parse_body(withdrawal), "Mercedes - Withdrawal Right of Review"
    )
    order = "Petition for review\nDECIDE that the Deposit be returned.\nReasons\nArticle 14.4.3 of the ISC."
    assert parse_body(order).decision == "DECIDE that the Deposit be returned."
