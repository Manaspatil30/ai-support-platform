from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_session
from app.models.user import User
from app.repositories.conversation import ConversationRepository
from app.schemas.chat import ChatMessageResponse, Citation
from app.schemas.conversations import ConversationListResponse, ConversationResponse

router = APIRouter()


@router.get("", response_model=ConversationListResponse)
async def list_conversations(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> ConversationListResponse:
    items = await ConversationRepository(session).list_for_org(current_user.organization_id)
    response = [
        ConversationResponse.model_validate(
            {
                **conversation.__dict__,
                "messages": [
                    ChatMessageResponse.model_validate(
                        {
                            **message.__dict__,
                            "citations": [Citation.model_validate(item) for item in message.citations],
                        }
                    )
                    for message in conversation.messages
                ],
            }
        )
        for conversation in items
    ]
    return ConversationListResponse(items=response)


@router.get("/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: str,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> ConversationResponse:
    conversation = await ConversationRepository(session).get_for_org(
        current_user.organization_id, conversation_id
    )
    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return ConversationResponse.model_validate(
        {
            **conversation.__dict__,
            "messages": [
                ChatMessageResponse.model_validate(
                    {
                        **message.__dict__,
                        "citations": [Citation.model_validate(item) for item in message.citations],
                    }
                )
                for message in conversation.messages
            ],
        }
    )
