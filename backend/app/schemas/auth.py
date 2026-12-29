"""
100 Days Challenge - Auth Schemas
Pydantic models for authentication request/response validation.
"""

from datetime import datetime
from typing import Annotated, Optional

from pydantic import AfterValidator, BaseModel, EmailStr, Field

# "Me@Example.com" and "me@example.com" are the same account
Email = Annotated[EmailStr, AfterValidator(str.lower)]


# ─── Request Schemas ───

class UserRegisterRequest(BaseModel):
    """Registration request payload."""
    email: Email
    password: str = Field(..., min_length=8, max_length=128)
    name: str = Field(..., min_length=2, max_length=100)


class UserLoginRequest(BaseModel):
    """Login request payload."""
    email: Email
    password: str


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
