from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import FeedbackValue, TicketStatus
from app.models.feedback import Feedback
from app.models.message import Message
from app.models.ticket import Ticket
from app.schemas.analytics import AnalyticsOverviewResponse


class AnalyticsService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def overview(self, organization_id: str) -> AnalyticsOverviewResponse:
        question_volume = await self.session.scalar(
            select(func.count(Message.id))
            .join(Message.conversation)
            .where(Message.role == "user", Message.conversation.has(organization_id=organization_id))
        )
        unresolved_queries = await self.session.scalar(
            select(func.count(Ticket.id)).where(
                Ticket.organization_id == organization_id,
                Ticket.status != TicketStatus.resolved,
            )
        )
        feedback_counts = await self.session.execute(
            select(
                func.sum(case((Feedback.value == FeedbackValue.positive, 1), else_=0)),
                func.sum(case((Feedback.value == FeedbackValue.negative, 1), else_=0)),
            )
            .join(Feedback.message)
            .where(Message.conversation.has(organization_id=organization_id))
        )
        positive, negative = feedback_counts.one()
        average_latency = await self.session.scalar(
            select(func.avg(Message.latency_ms))
            .join(Message.conversation)
            .where(Message.conversation.has(organization_id=organization_id))
        )
        return AnalyticsOverviewResponse(
            question_volume=question_volume or 0,
            unresolved_queries=unresolved_queries or 0,
            positive_feedback=int(positive or 0),
            negative_feedback=int(negative or 0),
            average_latency_ms=float(average_latency or 0.0),
        )
