"""Vaccine card extraction using Gemini API with a safe local fallback."""

import json
from pydantic import BaseModel, Field

from app.config import get_settings
from app.logging_utils import get_logger
from app.schedule_rules import flag_missing_birth_doses, normalize_vaccine_name

logger = get_logger("sahayika.extractor")

EXTRACTION_PROMPT = """
Extract vaccination card details from this image into strict JSON:
{
  "child_name": "",
  "mother_name": "",
  "father_name": "",
  "phone": "",
  "dob": "YYYY-MM-DD or dd/mm/yyyy or empty",
  "gender": "Male | Female | empty",
  "doses": [{"vaccine_name": "", "date_given": "dd/mm/yyyy"}],
  "flagged_fields": ["list any unreadable or uncertain field names"]
}
Return ONLY valid JSON. Do not invent values that are not on the card.
""".strip()


class ExtractedDose(BaseModel):
    vaccine_name: str
    date_given: str = ""


class ExtractedCardData(BaseModel):
    child_name: str = ""
    mother_name: str = ""
    father_name: str = ""
    phone: str = ""
    dob: str = ""
    gender: str = ""
    doses: list[ExtractedDose] = Field(default_factory=list)
    flagged_fields: list[str] = Field(default_factory=list)
    extractor_mode: str = "gemini"


def _compute_flags(data: ExtractedCardData) -> list[str]:
    """Flag missing or unclear identity fields so the ANM reviews them."""
    flags = set(data.flagged_fields)
    if not data.child_name.strip():
        flags.add("child_name")
    if not data.dob.strip():
        flags.add("dob")
    if not data.phone.strip():
        flags.add("phone")
    missing_birth = flag_missing_birth_doses([d.vaccine_name for d in data.doses])
    if missing_birth:
        flags.add("missing_birth_doses")
    return sorted(flags)


def extract_card_from_bytes(
    image_bytes: bytes,
    mime_type: str = "image/jpeg",
    filename: str = "card.jpg",
) -> ExtractedCardData:
    """Extract structured vaccine card fields via Gemini, or fallback if no key."""
    settings = get_settings()
    if not settings.gemini_api_key.strip():
        logger.info(
            "GEMINI_API_KEY not set; returning demo/fallback extraction for %s",
            filename,
        )
        fallback = ExtractedCardData(
            child_name="",
            mother_name="",
            father_name="",
            phone="",
            dob="",
            gender="",
            doses=[
                ExtractedDose(vaccine_name="OPV-0", date_given=""),
                ExtractedDose(vaccine_name="BCG", date_given=""),
            ],
            flagged_fields=["child_name", "dob", "phone", "gemini_key_missing"],
            extractor_mode="fallback_no_key",
        )
        fallback.flagged_fields = _compute_flags(fallback)
        return fallback

    from google import genai
    from google.genai import types

    client = genai.Client(api_key=settings.gemini_api_key)
    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=[
            types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
            EXTRACTION_PROMPT,
        ],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.0,
        ),
    )

    raw_text = (response.text or "{}").strip()
    parsed = json.loads(raw_text)
    data = ExtractedCardData(**parsed, extractor_mode="gemini")
    for dose in data.doses:
        dose.vaccine_name = normalize_vaccine_name(dose.vaccine_name)
    data.flagged_fields = _compute_flags(data)
    return data
