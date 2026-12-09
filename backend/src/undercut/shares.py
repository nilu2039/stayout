"""Short share links: `/s/<id>` stands for a question, so links don't carry the whole question.

The id is the start of a hash of the normalised question (case and spacing ignored, like the answer cache), so
asking the same question again gives the same link. Rows are kept forever; only the question is stored, the
answer comes from the answer cache or is generated again.

`./deploy.sh --data` leaves this table out of the dump so the server keeps its links, and the server never
runs Alembic (its schema comes from that dump): `ensure_table` creates the table there at API startup.
A change to this table needs a hand-run ALTER on the server.
"""

import base64
import hashlib
import logging

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from undercut.db import get_engine
from undercut.models import SharedQuestion

ID_LENGTH = 8  # 48 bits: collisions are negligible at this scale; a clash keeps the first question
ID_PATTERN = rf"^[A-Za-z0-9_-]{{{ID_LENGTH}}}$"

log = logging.getLogger(__name__)


def normalise(question: str) -> str:
    return " ".join(question.lower().split())


def share_id(question: str) -> str:
    digest = hashlib.sha256(normalise(question).encode()).digest()
    return base64.urlsafe_b64encode(digest).decode()[:ID_LENGTH]


def save(question: str) -> str | None:
    """Store the question under its id (first wording wins) and return the id; None if the database fails,
    so the answer is still returned (the page then shares a `?q=` link)."""
    sid = share_id(question)
    try:
        with Session(get_engine()) as session, session.begin():
            session.execute(insert(SharedQuestion).values(id=sid, question=question).on_conflict_do_nothing())
    except SQLAlchemyError:
        log.warning("share link not saved", exc_info=True)
        return None
    return sid


def question(sid: str) -> str | None:
    with Session(get_engine()) as session:
        return session.scalar(select(SharedQuestion.question).where(SharedQuestion.id == sid))


def ensure_table() -> None:
    SharedQuestion.metadata.tables[SharedQuestion.__tablename__].create(get_engine(), checkfirst=True)
