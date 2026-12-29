"""ANM card upload, extraction, review, and Google Sheets sync endpoints."""

import json
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.auth import require_role
from app.card_extractor import ExtractedDose, extract_card_from_bytes
from app.database import get_db
from app.logging_utils import get_logger, mask_name, mask_phone
from app.models import Patient, User, UserRole, VaccineCard, VaccineDose
from app.schedule_rules import flag_missing_birth_doses, normalize_vaccine_name
from app.sheets_sync import sync_card_to_sheets

logger = get_logger("sahayika.cards")
router = APIRouter(prefix="/cards", tags=["cards"])


class DoseInput(BaseModel):
    vaccine_name: str = Field(min_length=1, max_length=80)
    date_given: str = ""


class CardReviewRequest(BaseModel):
    child_name: str = Field(min_length=1, max_length=120)
    mother_name: str = ""
    father_name: str = ""
    phone: str = ""
    dob: str = ""
    gender: str = ""
    doses: list[DoseInput] = Field(default_factory=list)
    sync_to_sheets: bool = True


def _serialize_card(card: VaccineCard, db: Session) -> dict:
    extracted = json.loads(card.extracted_json or "{}")
    flagged = json.loads(card.flagged_fields_json or "[]")
    patient = db.get(Patient, card.patient_id) if card.patient_id else None
    doses = [{"vaccine_name": d.vaccine_name, "date_given": d.date_given} for d in card.doses]
    missing_birth = flag_missing_birth_doses([d["vaccine_name"] for d in doses])
    return {
        "id": card.id,
        "image_filename": card.image_filename,
        "status": card.status,
        "sheets_synced": card.sheets_synced,
        "child_name": patient.child_name if patient else extracted.get("child_name", ""),
        "mother_name": patient.mother_name if patient else extracted.get("mother_name", ""),
        "father_name": patient.father_name if patient else extracted.get("father_name", ""),
        "phone": patient.phone if patient else extracted.get("phone", ""),
        "dob": patient.dob if patient else extracted.get("dob", ""),
        "gender": patient.gender if patient else extracted.get("gender", ""),
        "doses": doses,
        "flagged_fields": flagged,
        "missing_birth_doses": missing_birth,
        "extractor_mode": extracted.get("extractor_mode", "gemini"),
    }


@router.post("/extract")
async def upload_and_extract_card(
    file: UploadFile = File(...),
    current_user: User = Depends(require_role(UserRole.ANM)),
    db: Session = Depends(get_db),
) -> dict:
    """Upload a vaccine card image, extract fields, and save a draft card."""
    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded image is empty",
        )

    extracted = extract_card_from_bytes(
        image_bytes=raw_bytes,
        mime_type=file.content_type or "image/jpeg",
        filename=file.filename or "card.jpg",
    )

    card = VaccineCard(
        uploaded_by_id=current_user.id,
        image_filename=file.filename or "card.jpg",
        status="needs_review",
        extracted_json=extracted.model_dump_json(),
        flagged_fields_json=json.dumps(extracted.flagged_fields),
    )
    db.add(card)
    db.flush()

    for dose in extracted.doses:
        db.add(
            VaccineDose(
                card_id=card.id,
                vaccine_name=normalize_vaccine_name(dose.vaccine_name),
                date_given=dose.date_given,
                verified_by_anm=False,
            )
        )
    db.commit()
    db.refresh(card)

    logger.info(
        "Card extracted card_id=%s child=%s phone=%s mode=%s",
        card.id,
        mask_name(extracted.child_name),
        mask_phone(extracted.phone),
        extracted.extractor_mode,
    )
    return _serialize_card(card, db)


@router.get("")
def list_cards(
    _current_user: User = Depends(require_role(UserRole.ANM)),
    db: Session = Depends(get_db),
) -> list[dict]:
    """List uploaded vaccine cards, newest first."""
    cards = db.query(VaccineCard).order_by(VaccineCard.id.desc()).all()
    return [_serialize_card(c, db) for c in cards]


@router.put("/{card_id}/review")
def review_card(
    card_id: int,
    payload: CardReviewRequest,
    current_user: User = Depends(require_role(UserRole.ANM)),
    db: Session = Depends(get_db),
) -> dict:
    """Save ANM-reviewed patient & dose fields and optionally sync to Sheets."""
    card = db.get(VaccineCard, card_id)
    if card is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Card not found")

    if card.patient_id:
        patient = db.get(Patient, card.patient_id)
    else:
        patient = None

    if patient is None:
        patient = Patient(
            child_name=payload.child_name.strip(),
            mother_name=payload.mother_name.strip(),
            father_name=payload.father_name.strip(),
            phone=payload.phone.strip(),
            dob=payload.dob.strip(),
            gender=payload.gender.strip(),
            area=current_user.area,
        )
        db.add(patient)
        db.flush()
        card.patient_id = patient.id
    else:
        patient.child_name = payload.child_name.strip()
        patient.mother_name = payload.mother_name.strip()
        patient.father_name = payload.father_name.strip()
        patient.phone = payload.phone.strip()
        patient.dob = payload.dob.strip()
        patient.gender = payload.gender.strip()

    db.query(VaccineDose).filter(VaccineDose.card_id == card.id).delete()
    for dose in payload.doses:
        db.add(
            VaccineDose(
                card_id=card.id,
                patient_id=patient.id,
                vaccine_name=normalize_vaccine_name(dose.vaccine_name),
                date_given=dose.date_given.strip(),
                verified_by_anm=True,
            )
        )

    card.status = "reviewed"
    card.flagged_fields_json = "[]"
    db.commit()
    db.refresh(card)

    result = _serialize_card(card, db)
    if payload.sync_to_sheets:
        sync_res = sync_card_to_sheets({"card_id": card.id, **result})
        card.sheets_synced = True
        db.commit()
        result["sheets_synced"] = True
        result["sheets_detail"] = sync_res

    logger.info(
        "Card reviewed card_id=%s child=%s phone=%s",
        card.id,
        mask_name(patient.child_name),
        mask_phone(patient.phone),
    )
    return result
