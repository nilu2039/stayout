"""Archive API and document fallbacks, without services or an OpenAI key."""

from collections.abc import Iterator
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from undercut.db import get_session
from undercut.decisions import explorer
from undercut.models import Decision, RegulationChunk
from undercut.server.main import app


@pytest.fixture
def client() -> Iterator[TestClient]:
    app.dependency_overrides[get_session] = lambda: Mock(spec=Session)
    try:
        yield TestClient(app)
    finally:
        del app.dependency_overrides[get_session]


def test_archive_filters_and_pagination(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    browse = Mock(return_value=(62, []))
    monkeypatch.setattr(explorer, "browse", browse)
    monkeypatch.setattr(explorer, "choices", Mock(return_value={"session": ["Race"]}))
    res = client.get(
        "/decisions",
        params={
            "driver": ["Charles Leclerc", "Max Verstappen"],
            "event": "São Paulo Grand Prix",
            "offence": ["causing_collision", "impeding"],
            "team": "Scuderia Ferrari HP",
            "session": "Race",
            "penalty": "time_penalty",
            "page": 5,
        },
    )
    assert res.json() == {
        "total": 62,
        "page": 5,
        "limit": 20,
        "choices": {"session": ["Race"]},
        "decisions": [],
    }
    assert browse.call_args.args[1] == explorer.BrowseQuery(
        driver=["Charles Leclerc", "Max Verstappen"],
        event=["São Paulo Grand Prix"],
        offence=["causing_collision", "impeding"],
        team="Scuderia Ferrari HP",
        session="Race",
        penalty="time_penalty",
        page=5,
    )
    for invalid in ("page=0", "limit=51", "driver=", "q=" + "x" * 121):
        assert client.get("/decisions?" + invalid).status_code == 422
    browse.assert_called_once()


def test_unknown_decision(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(explorer, "detail", Mock(return_value=None))
    assert client.get("/decisions/detail", params={"ref": "2026/British Grand Prix/999"}).status_code == 404
    assert client.get("/decisions/detail").status_code == 422


def test_cited_article_preserves_ref_and_falls_back_to_parent() -> None:
    db = Mock(spec=Session)
    parent = RegulationChunk(ref="ISC 12.4.1", issue=20260625)
    item = RegulationChunk(ref="B1.6.3a", issue=9)
    db.scalars.return_value = [RegulationChunk(ref="B1.6.3a", issue=8), item, parent]
    assert explorer.articles(db, ["ISC 12.4.1e", "B1.6.3a", "ISC App L Ch IV 2d"]) == [
        ("ISC 12.4.1e", parent),
        ("B1.6.3a", item),
        ("ISC App L Ch IV 2d", None),
    ]


def test_letter_without_a_decision_heading() -> None:
    letter = Decision(full_text="|**From**|Stewards|\n|||**Time**|13:57|\n\nSession stopped.\n\n**Signatures**")
    assert explorer.ruling(letter) == "Session stopped."
    letter.full_text = (
        "|**Date**<br>**Time**|12:00|\n\nCar 1 may start. Competitors are reminded of their rights."
    )
    assert explorer.ruling(letter) == "Car 1 may start."
    letter.decision_text = "No further action."
    assert explorer.ruling(letter) == letter.decision_text


def test_appendix_uses_only_its_latest_parts_in_numeric_order() -> None:
    db = Mock(spec=Session)
    article = RegulationChunk(ref="B1.1", issue=9, text="ordinary article")
    parts = [
        RegulationChunk(
            ref=f"APPENDIX B1.{number}",
            kind="appendix",
            parent_article="APPENDIX B1",
            text=str(number),
            issue=issue,
            pages=[number],
        )
        for issue, number in [(8, 3), (9, 1), (9, 10), (9, 2)]
    ]
    db.scalars.return_value = [article, *parts]
    refs = ["APPENDIX B1", "APPENDIX B1.1", "B1.1"]
    sources = dict(explorer.articles(db, refs))
    whole = sources["APPENDIX B1"]
    assert whole and whole.ref == "APPENDIX B1" and whole.issue == 9
    assert whole.text == "1\n2\n10" and whole.pages == [1, 2, 10]
    assert sources["APPENDIX B1.1"] is parts[1]
    assert sources["B1.1"] is article
