"""
100 Days Challenge - Auth Schemas
Pydantic models for authentication request/response validation.
"""

from datetime import datetime
from typing import Annotated, Optional

from pydantic import AfterValidator, BaseModel, EmailStr, Field

from app.schemas.text import Line

# "Me@Example.com" and "me@example.com" are the same account
Email = Annotated[EmailStr, AfterValidator(str.lower)]


def _no_zero_character(password: str) -> str:
    """bcrypt stops at it, so it refuses such a password."""
    if "\x00" in password:
        raise ValueError("zero character")
    return password


Password = Annotated[str, AfterValidator(_no_zero_character)]


# ─── Request Schemas ───

class UserRegisterRequest(BaseModel):
    """Registration request payload."""
    email: Email
    password: Password = Field(..., min_length=8, max_length=128)
    name: Line = Field(..., min_length=2, max_length=100)


class UserLoginRequest(BaseModel):
    """Login request payload."""
    email: Email
    password: Password


class RefreshTokenRequest(BaseModel):
    """Token refresh request."""
    refresh_token: str


# ─── Response Schemas ───

class TokenResponse(BaseModel):
    """JWT token pair response."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    """User profile response (safe, no password)."""
    id: str
    email: str
    name: str
    skill_level: Optional[str] = None
    onboarding_completed: bool
    readiness_score: float
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class AuthResponse(BaseModel):
    """Combined auth response with tokens and user info."""
    user: UserResponse
    tokens: TokenResponse
