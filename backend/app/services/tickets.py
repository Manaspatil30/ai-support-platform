from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ticket import Ticket
from app.models.user import User
from app.repositories.ticket import TicketRepository
from app.schemas.tickets import TicketCreateRequest, TicketResponse, TicketUpdateRequest


class TicketService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = TicketRepository(session)

    async def create(self, payload: TicketCreateRequest, current_user: User) -> TicketResponse:
        ticket = Ticket(
            organization_id=current_user.organization_id,
            conversation_id=payload.conversation_id,
            created_by_id=current_user.id,
            subject=payload.subject,
            description=payload.description,
        )
        self.session.add(ticket)
        await self.session.commit()
        await self.session.refresh(ticket)
        return TicketResponse.model_validate(ticket, from_attributes=True)

    async def list(self, organization_id: str) -> list[TicketResponse]:
        tickets = await self.repo.list_for_org(organization_id)
        return [TicketResponse.model_validate(ticket, from_attributes=True) for ticket in tickets]

    async def update(self, organization_id: str, ticket_id: str, payload: TicketUpdateRequest) -> TicketResponse:
        ticket = await self.repo.get_for_org(organization_id, ticket_id)
        if ticket is None:
            raise HTTPException(status_code=404, detail="Ticket not found")

        for field, value in payload.model_dump(exclude_none=True).items():
            setattr(ticket, field, value)

        await self.session.commit()
        await self.session.refresh(ticket)
        return TicketResponse.model_validate(ticket, from_attributes=True)
