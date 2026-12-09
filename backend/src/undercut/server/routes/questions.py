from fastapi import APIRouter, HTTPException, Path

from undercut import shares
from undercut.server.schemas import SharedQuestionResponse

router = APIRouter(tags=["questions"])


@router.get("/questions/{sid}")
def shared_question(sid: str = Path(pattern=shares.ID_PATTERN)) -> SharedQuestionResponse:
    """The question behind a share link (`/s/<id>` on the site); the page then asks it."""
    found = shares.question(sid)
    if found is None:
        raise HTTPException(404, "no question with this id")
    return SharedQuestionResponse(id=sid, question=found)
