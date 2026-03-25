from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_session
from app.models.feedback import Feedback
from app.models.user import User
from app.schemas.common import APIMessage
from app.schemas.feedback import FeedbackCreateRequest

router = APIRouter()


@router.post("", response_model=APIMessage)
async def create_feedback(
    payload: FeedbackCreateRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> APIMessage:
    feedback = Feedback(
        message_id=payload.message_id,
        user_id=current_user.id,
        value=payload.value,
        comment=payload.comment,
    )
    session.add(feedback)
    await session.commit()
    return APIMessage(message="Feedback submitted")
