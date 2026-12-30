"""Hindi/Hinglish/fuzzy patient name matching using indic-transliteration and RapidFuzz."""

import re
from indic_transliteration import sanscript
from indic_transliteration.sanscript import transliterate
from rapidfuzz import fuzz

_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")


def normalize_hinglish(text: str) -> str:
    """Transliterate Devanagari if present and fold common Hinglish spelling variants."""
    raw = text.strip()
    if not raw:
        return ""
    if _DEVANAGARI_RE.search(raw):
        raw = transliterate(raw, sanscript.DEVANAGARI, sanscript.ITRANS)

    s = raw.lower()
    # Fold common Hindi-to-English transliteration differences
    replacements = (
        ("aa", "a"),
        ("ee", "i"),
        ("oo", "u"),
        ("ph", "f"),
        ("sh", "s"),
        ("bh", "b"),
        ("dh", "d"),
        ("kh", "k"),
        ("th", "t"),
        ("v", "w"),
    )
    for src, dst in replacements:
        s = s.replace(src, dst)
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    return " ".join(s.split())


def score_patient_match(
    query_name: str,
    candidate_name: str,
    query_phone: str = "",
    candidate_phone: str = "",
    query_dob: str = "",
    candidate_dob: str = "",
) -> float:
    """Return a 0-100 confidence score combining normalized name, phone, and DOB."""
    q_norm = normalize_hinglish(query_name)
    c_norm = normalize_hinglish(candidate_name)

    if q_norm and c_norm:
        name_score = float(fuzz.WRatio(q_norm, c_norm))
    else:
        name_score = 0.0

    # Phone match helps narrow down families, while name still separates twins/mother-child
    phone_bonus = 0.0
    if query_phone.strip() and candidate_phone.strip():
        if query_phone.strip()[-10:] == candidate_phone.strip()[-10:]:
            phone_bonus = 15.0

    dob_bonus = 0.0
    if query_dob.strip() and candidate_dob.strip():
        if query_dob.strip() == candidate_dob.strip():
            dob_bonus = 15.0

    return min(100.0, round(name_score * 0.75 + phone_bonus + dob_bonus, 1))


def rank_patient_candidates(
    query_name: str,
    candidates: list[dict],
    query_phone: str = "",
    query_dob: str = "",
    min_score: float = 45.0,
) -> list[dict]:
    """Rank candidate patient dicts by match score descending."""
    ranked: list[dict] = []
    for cand in candidates:
        score = score_patient_match(
            query_name=query_name,
            candidate_name=cand.get("child_name") or cand.get("name") or "",
            query_phone=query_phone,
            candidate_phone=cand.get("phone") or cand.get("mobile") or "",
            query_dob=query_dob,
            candidate_dob=cand.get("dob") or "",
        )
        if score >= min_score:
            ranked.append({**cand, "match_score": score})

    ranked.sort(key=lambda item: item["match_score"], reverse=True)
    return ranked
