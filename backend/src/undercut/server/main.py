"""The FastAPI app: wires the route modules together. Endpoints are documented in docs/api/.

Layout: `routes/` (one router per resource), `schemas.py` (request/response models),
`answer_cache.py` and `rate_limit.py` (Redis-backed, fail open). Business logic stays in
`undercut.search` and `undercut.answer`; routes only translate HTTP to those calls.
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from undercut import shares
from undercut.config import get_settings
from undercut.server.routes import ask, decisions, health, questions, race_positions, replay, rules, search


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None]:
    shares.ensure_table()  # the server's schema comes from deploy.sh's dump, which leaves this table out
    yield


app = FastAPI(
    title="Undercut",
    description="Precedent finder for stewards' decisions. Non-commercial; not affiliated with Formula 1.",
    version="0.1.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)
for module in (health, search, decisions, ask, questions, race_positions, replay, rules):
    app.include_router(module.router)
