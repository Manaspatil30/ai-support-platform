from pydantic import BaseModel, EmailStr

from app.models.enums import UserRole
from app.schemas.common import TimestampedResponse


class RegisterRequest(BaseModel):
    organization_name: str
    full_name: str
    email: EmailStr
    password: str
    role: UserRole = UserRole.customer


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserResponse"


class TokenPayload(BaseModel):
    sub: str


class UserResponse(TimestampedResponse):
    organization_id: str
    email: EmailStr
    full_name: str
    role: UserRole
    is_active: bool


TokenResponse.model_rebuild()
