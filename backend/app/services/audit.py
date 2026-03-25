from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit_log import AuditLog


class AuditService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def log(
        self,
        *,
        action: str,
        entity_type: str,
        entity_id: str,
        actor_id: str | None,
        organization_id: str | None,
        payload: dict | None = None,
        ip_address: str | None = None,
    ) -> None:
        entry = AuditLog(
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            actor_id=actor_id,
            organization_id=organization_id,
            payload=payload or {},
            ip_address=ip_address,
        )
        self.session.add(entry)
        await self.session.flush()
