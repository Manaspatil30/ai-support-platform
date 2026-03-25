from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_session, require_roles
from app.models.user import User
from app.schemas.tickets import (
    TicketCreateRequest,
    TicketListResponse,
    TicketResponse,
    TicketUpdateRequest,
)
from app.services.tickets import TicketService

router = APIRouter()


@router.post("", response_model=TicketResponse)
async def create_ticket(
    payload: TicketCreateRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> TicketResponse:
    return await TicketService(session).create(payload, current_user)


@router.get("", response_model=TicketListResponse)
async def list_tickets(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles("admin", "support_agent")),
) -> TicketListResponse:
    items = await TicketService(session).list(current_user.organization_id)
    return TicketListResponse(items=items)


@router.patch("/{ticket_id}", response_model=TicketResponse)
async def update_ticket(
    ticket_id: str,
    payload: TicketUpdateRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles("admin", "support_agent")),
) -> TicketResponse:
    return await TicketService(session).update(current_user.organization_id, ticket_id, payload)
