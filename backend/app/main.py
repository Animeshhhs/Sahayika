"""FastAPI application entry point for Sahayika (Phase 1)."""

import re
import uuid
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.auth import (
    create_access_token,
    get_current_user,
    require_role,
    verify_password,
)
from app.cards_router import router as cards_router
from app.config import get_settings
from app.database import Base, SessionLocal, engine, get_db
from app.logging_utils import get_logger, mask_name, mask_phone
from app.models import User, UserRole
from app.queue_router import router as queue_router
from app.schemas import (
    AgentResponse,
    ExtensionCommandRequest,
    HealthResponse,
    LoginRequest,
    TokenResponse,
    UserOut,
)
from app.seed import seed_demo_users

logger = get_logger("sahayika.api")
settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Ensure tables exist and seed fake demo users in development/test."""
    Base.metadata.create_all(bind=engine)
    if settings.app_env in {"development", "test"}:
        with SessionLocal() as db:
            seed_demo_users(db)
    yield


app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_origin_regex=r"^chrome-extension://.*$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(cards_router)
app.include_router(queue_router)


@app.get("/health", response_model=HealthResponse, tags=["system"])
def health_check(db: Session = Depends(get_db)) -> HealthResponse:
    """Check API availability and database connectivity."""
    db_status = "ok"
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_status = "error"
    return HealthResponse(
        status="ok" if db_status == "ok" else "degraded",
        database=db_status,
        live_uwin_enabled=settings.live_uwin_enabled,
    )


@app.post("/auth/login", response_model=TokenResponse, tags=["auth"])
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """Authenticate an ANM or ASHA user and return a JWT."""
    user = db.query(User).filter(User.phone == payload.phone.strip()).first()
    if user is None or not verify_password(payload.password, user.password_hash):
        logger.warning("Failed login attempt for phone=%s", mask_phone(payload.phone))
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid phone or password",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is disabled",
        )

    token = create_access_token(user)
    logger.info(
        "Login succeeded role=%s user=%s phone=%s",
        user.role,
        mask_name(user.name),
        mask_phone(user.phone),
    )
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))


@app.get("/auth/me", response_model=UserOut, tags=["auth"])
def read_me(current_user: User = Depends(get_current_user)) -> UserOut:
    """Return the authenticated worker's profile."""
    return UserOut.model_validate(current_user)


@app.get("/anm/ping", tags=["anm"])
def anm_only_ping(
    current_user: User = Depends(require_role(UserRole.ANM)),
) -> dict[str, str]:
    """Sample ANM-only endpoint to verify role enforcement."""
    return {"status": "ok", "role": current_user.role, "area": current_user.area}


@app.get("/asha/ping", tags=["asha"])
def asha_only_ping(
    current_user: User = Depends(require_role(UserRole.ASHA)),
) -> dict[str, str]:
    """Sample ASHA-only endpoint to verify role enforcement."""
    return {"status": "ok", "role": current_user.role, "area": current_user.area}


@app.post("/extension/interpret", response_model=AgentResponse, tags=["extension"])
def interpret_extension_command(
    payload: ExtensionCommandRequest,
    current_user: User = Depends(require_role(UserRole.ANM)),
) -> AgentResponse:
    """Turn a typed ANM order into a structured U-WIN search action (Phase 2)."""
    session_id = payload.session_id or uuid.uuid4().hex[:8]
    raw = payload.message.strip()

    # Detect 10-digit mobile number (or 6+ digits) first
    digits_match = re.search(r"\b\d{6,12}\b", raw)
    if digits_match:
        query = digits_match.group(0)
        search_by = "Mobile"
        logger.info(
            "Extension search intent role=%s by=%s target=%s",
            current_user.role,
            search_by,
            mask_phone(query),
        )
    else:
        # Strip common command words to isolate the name or Reference ID
        cleaned = re.sub(
            r"^(search|find|lookup|look up|check|get)\s+(for\s+)?(patient\s+|child\s+|member\s+)?",
            "",
            raw,
            flags=re.IGNORECASE,
        ).strip()
        query = cleaned or raw
        search_by = "Reference ID" if query.upper().startswith("REF") else "Name"
        logger.info(
            "Extension search intent role=%s by=%s target=%s",
            current_user.role,
            search_by,
            mask_name(query),
        )

    return AgentResponse(
        session_id=session_id,
        status="action_required",
        reply=f"Searching U-WIN by {search_by}: '{query}'. Please confirm the matching patient.",
        toolsUsed=["parse_uwin_search"],
        data={
            "action": "uwin_search",
            "searchBy": search_by,
            "query": query,
        },
        suggestedActions=["Confirm match", "Try another name or phone"],
    )
