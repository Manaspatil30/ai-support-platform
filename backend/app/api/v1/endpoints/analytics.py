from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_session, require_roles
from app.models.user import User
from app.schemas.analytics import AnalyticsOverviewResponse
from app.services.analytics import AnalyticsService

router = APIRouter()


@router.get("/overview", response_model=AnalyticsOverviewResponse)
async def analytics_overview(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(require_roles("admin", "support_agent")),
) -> AnalyticsOverviewResponse:
    return await AnalyticsService(session).overview(current_user.organization_id)
