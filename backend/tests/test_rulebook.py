from collections.abc import Iterator
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from undercut import db
from undercut.config import get_settings
from undercut.decisions import explorer
from undercut.models import RegulationChunk
from undercut.regulations import rulebook
from undercut.server.main import app


@pytest.fixture
def client() -> Iterator[TestClient]:
    app.dependency_overrides[db.get_session] = lambda: Mock(spec=Session)
    try:
        yield TestClient(app)
    finally:
        del app.dependency_overrides[db.get_session]


def test_browse(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    row = RegulationChunk(ref="PG.42", section="PG", text="Pit lane\nspeeding")
    browse = Mock(return_value=(1, [row]))
    monkeypatch.setattr(rulebook, "browse", browse)
    result = client.get("/rules?section=PG&q=+speed+").json()
    assert result["entries"][0]["preview"] == "Pit lane speeding"
    assert browse.call_args.args[1:] == ("PG", "speed", 1)
    for query in ("section=Z", "page=0", "q=" + "x" * 121):
        assert client.get("/rules?" + query).status_code == 422
    browse.assert_called_once()


def test_resolve() -> None:
    session = Mock(spec=Session)
    item = RegulationChunk(ref="B1.6.3a")
    parent = RegulationChunk(ref="ISC 12.4.1")
    session.scalars.return_value = [item, parent]
    assert rulebook.resolve(session, "B1.6.3(a)(iii)") is item
    assert rulebook.resolve(session, "ISC 12.4.1e") is parent
    assert rulebook.resolve(session, "ISC App L Ch IV 2d") is None


def test_source_and_missing(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    row = RegulationChunk(
        ref="DSG.A", section="DSG", doc_type="guideline", issue=1, pages=[1], text="Overtaking"
    )
    monkeypatch.setattr(rulebook, "resolve", Mock(side_effect=[row, None, None]))
    monkeypatch.setattr(explorer, "citing", Mock(return_value=[]))
    data = client.get("/rules/detail?ref=DSG.A").json()
    assert (data["doc_type"], data["pages"], data["issue"]) == ("guideline", [1], 1)
    assert client.get("/rules/detail?ref=missing").status_code == 404
    assert client.post("/rules/explain?ref=missing").status_code == 404


def test_explanation_cache_and_shared_limits(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    row = RegulationChunk(ref="B1.8.5", doc_type="regulation", issue=9, text="Driving")
    monkeypatch.setattr(rulebook, "resolve", Mock(return_value=row))
    generate = Mock(return_value="Plain English")
    monkeypatch.setattr(rulebook, "explain", generate)
    monkeypatch.setattr(get_settings(), "openai_api_key", "test")
    store: dict[str, str] = {}
    monkeypatch.setattr(db, "cache_get", store.get)

    def put(key: str, value: str, ttl: int) -> None:
        store[key] = value

    monkeypatch.setattr(db, "cache_set", put)
    token = Mock(return_value=True)
    monkeypatch.setattr(db, "take_token", token)
    url = "/rules/explain?ref=B1.8.5"
    assert client.post(url).json() == {"explanation": "Plain English"}
    token.return_value = False
    assert client.post(url).status_code == 200
    token.assert_called_once()
    row.text = "Revised"
    assert client.post(url).status_code == 429
    token.return_value = True
    monkeypatch.setattr(get_settings(), "ask_daily_spend_cap_usd", 0)
    assert client.post(url).status_code == 503
    generate.assert_called_once()
