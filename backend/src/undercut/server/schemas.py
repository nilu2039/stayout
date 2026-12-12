"""Request and response models for the HTTP API (see docs/api.md)."""

from datetime import date as Date
from datetime import datetime

from pydantic import BaseModel, Field

from undercut.decisions.explorer import DecisionScope
from undercut.replays import Timing


class HealthResponse(BaseModel):
    status: str
    postgres: str
    redis: str


class SearchHit(BaseModel):
    kind: str  # decision | regulation | guideline
    ref: str
    title: str | None
    score: float
    articles: list[str]


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class CitedDecision(BaseModel):
    ref: str  # "2026/Las Vegas Grand Prix/64"
    title: str | None
    url: str | None  # the FIA PDF


class MatchingCounts(BaseModel):
    """Every 2026 decision matching the question's scope (offence types, drivers, events), counted in SQL."""

    filters: DecisionScope
    total: int
    in_tables: int  # multi-driver decisions (deleted lap times, SC2-SC1 times)
    by_outcome: dict[str, int]  # "penalty": 12, most first
    by_penalty_type: dict[str, int]  # "time_penalty": 5, most first


class AskResponse(BaseModel):
    question: str
    answer: str  # inline citations as [ref]
    cited_decisions: list[CitedDecision]
    cited_articles: list[str]
    matching: MatchingCounts | None = None  # null when the question is about one incident or a rule
    id: str | None = None  # share link id: /s/<id> on the site; null if it could not be stored
    cached: bool = False


class SharedQuestionResponse(BaseModel):
    id: str
    question: str


class CarPositions(BaseModel):
    car_number: int
    driver_code: str  # "LEC"
    involved: bool  # the decision's car or a car its Fact names
    positions: list[int]  # position at the end of lap 1, 2, ...; shorter if the car retired


class RacePositions(BaseModel):
    ref: str
    event: str
    laps: int
    incident_lap: int | None  # from the OpenF1 replay, else a lap the decision states
    cars: list[CarPositions]  # finishing order


class ReplayPositions(BaseModel):
    t: list[float]  # seconds from the incident
    x: list[int]
    y: list[int]


class ReplayTelemetry(BaseModel):
    t: list[float]
    speed: list[int]  # km/h
    throttle: list[int]  # %
    brake: list[int]  # 0 or 100
    gear: list[int]


class ReplayCar(BaseModel):
    car_number: int
    driver_code: str
    pos: ReplayPositions
    tel: ReplayTelemetry


class ReplayResponse(BaseModel):
    ref: str
    at: datetime  # the incident, UTC, from race control
    message: str  # the race control message it was matched to
    turn: int | None
    lap: int | None  # the decision's first car's lap at `at`
    timing: Timing  # what `at` is (replays.Timing)
    track: list[list[int]]  # [[x, y], ...] one lap; empty if no outline is stored
    cars: list[ReplayCar]


class DecisionSummary(BaseModel):
    ref: str
    title: str
    date: Date | None
    event: str
    doc_number: int
    session: str | None
    driver: str | None
    drivers: list[str]
    team: str | None
    offence_type: str | None
    penalty_type: str | None
    penalty_value: str | None
    outcome: str | None
    has_replay: bool


class DecisionPage(BaseModel):
    total: int
    page: int
    limit: int
    choices: dict[str, list[str]]
    decisions: list[DecisionSummary]


class ArticleText(BaseModel):
    ref: str
    doc_type: str
    issue: int
    pages: list[int] | None
    text: str


class DecisionArticle(BaseModel):
    ref: str
    source: ArticleText | None


class DecisionDetail(DecisionSummary):
    url: str
    decision: str | None
    reasons: str | None
    penalty_points: int | None
    articles: list[DecisionArticle]
    similar: list[DecisionSummary]


class RuleEntry(BaseModel):
    ref: str
    section: str
    title: str | None
    part: str | None
    preview: str


class RulePage(BaseModel):
    total: int
    entries: list[RuleEntry]


class RuleDetail(ArticleText):
    section: str
    title: str | None
    part: str | None
    issue_date: Date | None
    decisions: list[DecisionSummary]


class Explanation(BaseModel):
    explanation: str
