"""Answer helpers that need no database or model."""

from typing import Any

from undercut.answer import (
    Scope,
    Tally,
    compare_incident,
    counts,
    inline_refs,
    keep_known,
    normalise_citation,
    row_drivers,
)
from undercut.decisions.pipeline import fill_title_drivers
from undercut.evals import citation_recall
from undercut.models import Decision


def test_keep_known_drops_unretrieved_and_duplicates() -> None:
    known = {"2026/Las Vegas Grand Prix/64", "B5.13.2"}
    cited = ["B5.13.2", "B9.9.9", "B5.13.2", "2026/Las Vegas Grand Prix/64"]
    assert keep_known(cited, known) == ["B5.13.2", "2026/Las Vegas Grand Prix/64"]


def test_citation_recall_counts_parent_article_for_items() -> None:
    item = {
        "expected_docs": ["2026/Las Vegas Grand Prix/64", "2026/Canadian Grand Prix/98"],
        "expected_articles": ["B1.6.3a"],
    }
    assert citation_recall(item, ["2026/Las Vegas Grand Prix/64"], ["B1.6.3"]) == (0.5, 1.0)
    assert citation_recall({}, [], []) == (None, None)


def test_normalise_citation_to_stored_form() -> None:
    assert normalise_citation("B5.13.2(b)") == "B5.13.2b"
    assert normalise_citation("B5.13.2a.") == "B5.13.2a"
    assert normalise_citation("PG.61") == "PG.61"  # guideline refs are left alone
    assert normalise_citation("ISC App L Ch IV 2d") == "ISC App L Ch IV 2d"


def test_keep_known_accepts_item_of_known_article() -> None:
    assert keep_known(["B5.13.2(b)", "B5.13.3a"], {"B5.13.2"}) == ["B5.13.2b"]


def test_inline_refs_splits_bracket_groups() -> None:
    text = "Fined [2026/Las Vegas Grand Prix/64] under [B5.13.2(b)]; see [PG.42, PG.43; PG.44]."
    assert inline_refs(text) == ["2026/Las Vegas Grand Prix/64", "B5.13.2(b)", "PG.42", "PG.43", "PG.44"]


def test_counts_block() -> None:
    t = Tally(84, 64, {"penalty": 78, "no_further_action": 6}, {"lap_time_deleted": 59, "time_penalty": 5})
    assert counts(t) == (
        "COUNTS (all 84 matching decisions; 64 of them are multi-driver tables such as deleted lap times):\n"
        "outcome: penalty 78, no_further_action 6\npenalty type: lap_time_deleted 59, time_penalty 5"
    )


def test_table_row_drivers_show_asked_driver_first() -> None:
    table_row = Decision(drivers=["Oscar Piastri", "Lance Stroll", "Lewis Hamilton", "Lando Norris"])
    assert row_drivers(table_row, ["Lewis Hamilton"]) == "Lewis Hamilton +3 others"
    assert row_drivers(table_row, []) == "Oscar Piastri, Lance Stroll, Lewis Hamilton +1 others"
    assert row_drivers(Decision(drivers=["Isack Hadjar"]), []) == "Isack Hadjar"
    assert row_drivers(Decision(drivers=[]), []) == "-"


def test_fill_title_drivers_from_car_number() -> None:
    rows: list[dict[str, Any]] = [
        {
            "car_number": 30,
            "driver": "Liam Lawson",
            "drivers": ["Liam Lawson"],
            "title": "Infringement - Car 30 - X",
        },
        {"car_number": None, "driver": None, "drivers": [], "title": "Decision - Car 30 - Permission to start"},
        {"car_number": None, "driver": None, "drivers": [], "title": "Decision - Car 99 - Permission to start"},
    ]
    fill_title_drivers(rows)
    assert [r["drivers"] for r in rows] == [["Liam Lawson"], ["Liam Lawson"], []]


def test_compare_incident_drops_driver_and_event() -> None:
    # without an event there is no incident row to look up (no database call): keep the named offence only
    s = Scope(offence_types=["causing_collision"], events=[], drivers=["Lewis Hamilton"], incident=True)
    assert compare_incident(s) == Scope(
        offence_types=["causing_collision"], events=[], drivers=[], incident=True
    )
    listing = Scope(offence_types=[], events=["Las Vegas Grand Prix"], drivers=["Lewis Hamilton"])
    assert compare_incident(listing) is listing
