"""Deterministic immunization schedule rules (Bihar / UIP card).

All due-date calculations and missing-dose flags live here in plain Python,
never delegated to an LLM.
"""

from datetime import date, timedelta

BIRTH_VACCINES = ("OPV-0", "Hep B", "BCG")

SCHEDULE_GROUPS: list[tuple[str, int, tuple[str, ...]]] = [
    ("Birth", 0, BIRTH_VACCINES),
    ("6 weeks", 42, ("OPV-1", "RVV-1", "fIPV-1", "PCV-1", "Penta-1")),
    ("10 weeks", 70, ("OPV-2", "RVV-2", "Penta-2")),
    ("14 weeks", 98, ("OPV-3", "RVV-3", "fIPV-2", "PCV-2", "Penta-3")),
    ("9-12 months", 274, ("Vitamin A-1", "fIPV-3", "PCV booster", "MR-1", "JE-1")),
    ("16-24 months", 487, ("OPV Booster", "Vitamin A-2", "MR-2", "JE-2", "DPT Booster-1")),
    ("5-6 years", 1825, ("DPT Booster-2",)),
    ("10 years", 3650, ("Td-10",)),
    ("16 years", 5840, ("Td-16",)),
]

ALL_VACCINES: set[str] = {
    vaccine for _, _, vaccines in SCHEDULE_GROUPS for vaccine in vaccines
} | {f"Vit-A-{i}" for i in range(3, 10)}


def normalize_vaccine_name(raw: str) -> str:
    """Normalize common spacing/casing variants to canonical card names."""
    cleaned = " ".join(raw.strip().split())
    lower = cleaned.lower()
    aliases = {
        "opv 0": "OPV-0",
        "opv-0": "OPV-0",
        "hep b": "Hep B",
        "hepb": "Hep B",
        "hep-b": "Hep B",
        "bcg": "BCG",
        "opv-1": "OPV-1",
        "rvv-1": "RVV-1",
        "fipv-1": "fIPV-1",
        "pcv-1": "PCV-1",
        "penta-1": "Penta-1",
        "opv-2": "OPV-2",
        "rvv-2": "RVV-2",
        "penta-2": "Penta-2",
        "opv-3": "OPV-3",
        "rvv-3": "RVV-3",
        "fipv-2": "fIPV-2",
        "pcv-2": "PCV-2",
        "penta-3": "Penta-3",
        "vitamin a-1": "Vitamin A-1",
        "vit-a-1": "Vitamin A-1",
        "fipv-3": "fIPV-3",
        "pcv booster": "PCV booster",
        "mr-1": "MR-1",
        "je-1": "JE-1",
        "opv booster": "OPV Booster",
        "vitamin a-2": "Vitamin A-2",
        "mr-2": "MR-2",
        "je-2": "JE-2",
        "dpt booster-1": "DPT Booster-1",
        "dpt booster-2": "DPT Booster-2",
    }
    return aliases.get(lower, cleaned)


def flag_missing_birth_doses(recorded_vaccines: list[str]) -> list[str]:
    """Return any birth doses (OPV-0, Hep B, BCG) missing from recorded doses."""
    normalized = {normalize_vaccine_name(v) for v in recorded_vaccines if v.strip()}
    return [v for v in BIRTH_VACCINES if v not in normalized]


def compute_due_dates(dob: date) -> list[dict[str, str | list[str]]]:
    """Compute due dates for each age milestone from a child's date of birth."""
    return [
        {
            "age_group": age_group,
            "due_date": (dob + timedelta(days=days)).isoformat(),
            "vaccines": list(vaccines),
        }
        for age_group, days, vaccines in SCHEDULE_GROUPS
    ]
