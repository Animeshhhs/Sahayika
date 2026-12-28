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


class ExtensionCommandRequest(BaseModel):
    """Typed order sent by the ANM from the extension chat panel."""

    message: str = Field(min_length=1, max_length=500)
    session_id: str | None = None
    page_state: str | None = None


class AgentResponse(BaseModel):
    """Consistent JSON contract shared across web, extension, and backend."""

    session_id: str
    status: str
    reply: str
    toolsUsed: list[str]
    data: dict
    suggestedActions: list[str]
