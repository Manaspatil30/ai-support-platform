from __future__ import annotations

import time
from collections.abc import AsyncGenerator
import json

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.conversation import Conversation
from app.models.enums import MessageRole
from app.models.message import Message
from app.models.user import User
from app.repositories.conversation import ConversationRepository
from app.schemas.chat import ChatMessageResponse, ChatQueryRequest, ChatQueryResponse, Citation
from app.schemas.tickets import TicketCreateRequest
from app.services.llm import LLMService
from app.services.retrieval import RetrievalService
from app.services.tickets import TicketService


class ChatService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.conversations = ConversationRepository(session)
        self.retrieval = RetrievalService(session)
        self.llm = LLMService()
        self.tickets = TicketService(session)

    async def query(self, payload: ChatQueryRequest, current_user: User) -> ChatQueryResponse:
        return await self._generate_response(payload, current_user)

    async def stream_query(
        self,
        payload: ChatQueryRequest,
        current_user: User,
    ) -> AsyncGenerator[str, None]:
        response = await self._generate_response(payload, current_user)
        for token in response.answer.content.split():
            yield f"data: {token} \n\n"

        citations = [citation.model_dump() for citation in response.answer.citations]
        meta = {
            "conversation_id": response.conversation_id,
            "escalated": response.escalated,
            "ticket_id": response.ticket_id,
            "clarification_question": response.clarification_question,
            "citations": citations,
        }
        yield f"event: complete\ndata: {json.dumps(meta)}\n\n"

    async def _generate_response(
        self,
        payload: ChatQueryRequest,
        current_user: User,
    ) -> ChatQueryResponse:
        conversation = await self._get_or_create_conversation(payload, current_user)

        user_message = Message(
            conversation_id=conversation.id,
            role=MessageRole.user,
            content=payload.question,
            citations=[],
        )
        self.session.add(user_message)
        await self.session.flush()

        started_at = time.perf_counter()
        contexts = await self.retrieval.retrieve(
            question=payload.question,
            organization_id=current_user.organization_id,
        )
        confidence = self.retrieval.confidence_score(contexts)

        escalated = False
        ticket_id: str | None = None
        clarification_question: str | None = None

        if confidence < 0.2:
            clarification_question = (
                "I’m not confident I found the right article. Could you share your product area, account type, or exact error?"
            )

        answer_text = await self.llm.answer_question(question=payload.question, contexts=contexts)
        if confidence < 0.15:
            escalated = True
            ticket = await self.tickets.create(
                TicketCreateRequest(
                    conversation_id=conversation.id,
                    subject=f"Escalated: {payload.question[:60]}",
                    description=payload.question,
                ),
                current_user,
            )
            ticket_id = ticket.id

        assistant_message = Message(
            conversation_id=conversation.id,
            role=MessageRole.assistant,
            content=answer_text,
            citations=[
                {
                    "chunk_id": item["chunk_id"],
                    "document_id": item["document_id"],
                    "title": item["title"],
                    "section": item["section"],
                    "snippet": item["snippet"],
                    "score": item["score"],
                }
                for item in contexts
            ],
            confidence_score=confidence,
            latency_ms=(time.perf_counter() - started_at) * 1000,
        )
        self.session.add(assistant_message)
        await self.session.commit()
        await self.session.refresh(assistant_message)

        answer = ChatMessageResponse.model_validate(
            {
                **assistant_message.__dict__,
                "citations": [Citation.model_validate(item) for item in assistant_message.citations],
            }
        )
        return ChatQueryResponse(
            conversation_id=conversation.id,
            answer=answer,
            escalated=escalated,
            ticket_id=ticket_id,
            clarification_question=clarification_question,
        )

    async def _get_or_create_conversation(
        self,
        payload: ChatQueryRequest,
        current_user: User,
    ) -> Conversation:
        if payload.conversation_id:
            conversation = await self.conversations.get_for_org(current_user.organization_id, payload.conversation_id)
            if conversation is None:
                raise HTTPException(status_code=404, detail="Conversation not found")
            return conversation

        conversation = Conversation(
            organization_id=current_user.organization_id,
            customer_id=current_user.id,
            title=payload.question[:80],
        )
        self.session.add(conversation)
        await self.session.flush()
        return conversation
