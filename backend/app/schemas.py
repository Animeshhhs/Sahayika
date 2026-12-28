"""Pydantic request and response schemas."""

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    """Credentials submitted by an ANM or ASHA worker."""

    phone: str = Field(min_length=6, max_length=20)
    password: str = Field(min_length=4, max_length=128)


class UserOut(BaseModel):
    """Public user profile returned to the frontend."""

    id: int
    name: str
    phone: str
    role: str
    area: str

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    """JWT login response."""

    access_token: str
    token_type: str = "bearer"
    user: UserOut


class HealthResponse(BaseModel):
    """Response from GET /health."""

    status: str
    database: str
    live_uwin_enabled: bool
