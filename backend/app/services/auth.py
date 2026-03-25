from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, get_password_hash, verify_password
from app.models.organization import Organization
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.users = UserRepository(session)

    async def register(self, payload: RegisterRequest) -> TokenResponse:
        existing_user = await self.users.get_by_email(payload.email)
        if existing_user is not None:
            raise ValueError("User already exists")

        org_result = await self.session.execute(
            select(Organization).where(Organization.name == payload.organization_name)
        )
        organization = org_result.scalar_one_or_none()
        if organization is None:
            organization = Organization(name=payload.organization_name)
            self.session.add(organization)
            await self.session.flush()

        user = User(
            organization_id=organization.id,
            email=payload.email,
            full_name=payload.full_name,
            hashed_password=get_password_hash(payload.password),
            role=payload.role,
        )
        await self.users.add(user)
        await self.session.commit()
        await self.session.refresh(user)

        return TokenResponse(
            access_token=create_access_token(user.id),
            user=UserResponse.model_validate(user, from_attributes=True),
        )

    async def login(self, payload: LoginRequest) -> TokenResponse:
        user = await self.users.get_by_email(payload.email)
        if user is None or not verify_password(payload.password, user.hashed_password):
            raise ValueError("Invalid credentials")

        return TokenResponse(
            access_token=create_access_token(user.id),
            user=UserResponse.model_validate(user, from_attributes=True),
        )

    async def get_user_by_id(self, user_id: str) -> User | None:
        return await self.users.get_by_id(user_id)
