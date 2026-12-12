import logging

import openai
from fastapi import APIRouter, HTTPException, Request

from undercut import answer, shares
from undercut.server import answer_cache, rate_limit, spend_cap
from undercut.server.schemas import AskRequest, AskResponse, CitedDecision, MatchingCounts

log = logging.getLogger(__name__)
router = APIRouter(tags=["ask"])


@router.post("/ask")
def ask(body: AskRequest, request: Request) -> AskResponse:
    """A cited answer. Cached answers are returned first and count towards neither limit."""
    if cached := answer_cache.get(body.question):
        return cached.model_copy(update={"id": shares.save(body.question)})
    rate_limit.enforce(request)
    spend_cap.check()

    try:
        with spend_cap.track():
            result = answer.ask(body.question)
    except (
        openai.APIError
    ) as e:  # expired key, outage, quota: a 503 the page can show (a 500 has no CORS headers)
        log.error("model call failed: %s", e)
        raise HTTPException(503, "new answers are unavailable right now; try again later") from e
    response = AskResponse(
        question=body.question,
        answer=result.answer,
        cited_decisions=[CitedDecision(**vars(d)) for d in result.cited_decisions],
        cited_articles=result.cited_articles,
        matching=MatchingCounts(filters=result.scope.decision_scope(), **vars(result.tally))
        if result.tally
        else None,
        id=shares.save(body.question),
    )
    answer_cache.put(response)
    return response
