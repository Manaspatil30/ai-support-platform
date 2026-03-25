from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ticket import Ticket


class TicketRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list_for_org(self, organization_id: str) -> list[Ticket]:
        result = await self.session.execute(
            select(Ticket).where(Ticket.organization_id == organization_id).order_by(Ticket.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_for_org(self, organization_id: str, ticket_id: str) -> Ticket | None:
        result = await self.session.execute(
            select(Ticket).where(Ticket.organization_id == organization_id, Ticket.id == ticket_id)
        )
        return result.scalar_one_or_none()
