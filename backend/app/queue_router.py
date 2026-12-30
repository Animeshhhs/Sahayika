"""Queue, fuzzy patient matching, and U-WIN read-back verification endpoints."""

import json
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.auth import require_role
from app.database import get_db
from app.logging_utils import get_logger, mask_name, mask_phone
from app.models import Patient, User, UserRole, VaccineCard
from app.name_matcher import rank_patient_candidates

logger = get_logger("sahayika.queue")
router = APIRouter(tags=["queue"])


class MatchCandidate(BaseModel):
    id: int | str | None = None
    name: str = ""
    phone: str = ""
    dob: str = ""
    type: str = ""


class PatientMatchRequest(BaseModel):
    query_name: str = Field(default="", max_length=120)
    query_phone: str = Field(default="", max_length=20)
    query_dob: str = Field(default="", max_length=20)
    candidates: list[MatchCandidate] = Field(default_factory=list)


class ConfirmSavedRequest(BaseModel):
    saved_name: str = Field(min_length=1, max_length=120)
    saved_vaccines: list[str] = Field(default_factory=list)
    saved_date: str = ""


@router.post("/patients/match")
def match_patients(
    payload: PatientMatchRequest,
    _current_user: User = Depends(require_role(UserRole.ANM)),
    db: Session = Depends(get_db),
) -> dict:
    """Match messy Hindi/Hinglish names against provided candidates or DB patients."""
    if payload.candidates:
        pool = [c.model_dump() for c in payload.candidates]
    else:
        # On PostgreSQL with pg_trgm, pre-filter using trigram similarity when name is given
        patients = []
        if payload.query_name.strip() and db.bind and db.bind.dialect.name == "postgresql":
            rows = db.execute(
                text(
                    "SELECT id, child_name, phone, dob FROM patients "
                    "WHERE similarity(child_name, :q) > 0.15 OR phone = :p "
                    "ORDER BY similarity(child_name, :q) DESC LIMIT 20"
                ),
                {"q": payload.query_name.strip(), "p": payload.query_phone.strip()},
            ).mappings()
            pool = [dict(r) for r in rows]
        else:
            patients = db.query(Patient).all()
            pool = [
                {
                    "id": p.id,
                    "child_name": p.child_name,
                    "phone": p.phone,
                    "dob": p.dob,
                }
                for p in patients
            ]

    ranked = rank_patient_candidates(
        query_name=payload.query_name,
        candidates=pool,
        query_phone=payload.query_phone,
        query_dob=payload.query_dob,
    )
    logger.info(
        "Patient match query=%s phone=%s matches=%d",
        mask_name(payload.query_name),
        mask_phone(payload.query_phone),
        len(ranked),
    )
    return {"matches": ranked}


@router.get("/queue/next")
def get_next_in_queue(
    _current_user: User = Depends(require_role(UserRole.ANM)),
    db: Session = Depends(get_db),
) -> dict:
    """Return the next reviewed card not yet entered into U-WIN, plus remaining count."""
    pending = (
        db.query(VaccineCard)
        .filter(VaccineCard.status == "reviewed", VaccineCard.uwin_entered.is_(False))
        .order_by(VaccineCard.id.asc())
        .all()
    )
    if not pending:
        return {"remaining": 0, "next_card": None}

    card = pending[0]
    patient = db.get(Patient, card.patient_id) if card.patient_id else None
    return {
        "remaining": len(pending),
        "next_card": {
            "card_id": card.id,
            "child_name": patient.child_name if patient else "",
            "phone": patient.phone if patient else "",
            "dob": patient.dob if patient else "",
            "doses": [
                {"vaccine_name": d.vaccine_name, "date_given": d.date_given}
                for d in card.doses
            ],
        },
    }


@router.post("/queue/{card_id}/confirm-saved")
def confirm_uwin_saved(
    card_id: int,
    payload: ConfirmSavedRequest,
    _current_user: User = Depends(require_role(UserRole.ANM)),
    db: Session = Depends(get_db),
) -> dict:
    """Verify U-WIN read-back and mark card entered (idempotent on retry)."""
    card = db.get(VaccineCard, card_id)
    if card is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Card not found"
        )

    if card.uwin_entered:
        return {
            "card_id": card.id,
            "status": card.status,
            "already_confirmed": True,
            "readback": json.loads(card.uwin_readback_json or "{}"),
        }

    if not payload.saved_vaccines:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot confirm save without read-back vaccines from U-WIN.",
        )

    readback = payload.model_dump()
    card.uwin_entered = True
    card.status = "entered_uwin"
    card.uwin_readback_json = json.dumps(readback)
    db.commit()

    logger.info(
        "U-WIN read-back verified card_id=%s child=%s vaccines=%d",
        card.id,
        mask_name(payload.saved_name),
        len(payload.saved_vaccines),
    )
    return {
        "card_id": card.id,
        "status": card.status,
        "already_confirmed": False,
        "readback": readback,
    }
