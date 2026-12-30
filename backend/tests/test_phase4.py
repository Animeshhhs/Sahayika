"""Phase 4 tests: Hindi/Hinglish matching, queue next, and idempotent read-back."""

import os
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

os.environ["APP_ENV"] = "test"
os.environ["DATABASE_URL"] = "sqlite:///./test_sahayika_p4.db"
os.environ["JWT_SECRET"] = "test-secret-key"

from app.card_extractor import ExtractedCardData, ExtractedDose  # noqa: E402
from app.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.name_matcher import normalize_hinglish, rank_patient_candidates  # noqa: E402
from app.seed import seed_demo_users  # noqa: E402

TEST_DB_URL = "sqlite:///./test_sahayika_p4.db"
test_engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)


def override_get_db() -> Generator[Session, None, None]:
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def setup_database():
    app.dependency_overrides[get_db] = override_get_db
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    with TestingSessionLocal() as db:
        seed_demo_users(db)
    yield
    Base.metadata.drop_all(bind=test_engine)


def _login(client: TestClient, phone: str, password: str) -> dict[str, str]:
    resp = client.post("/auth/login", json={"phone": phone, "password": password})
    assert resp.status_code == 200
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def test_hindi_and_hinglish_matching():
    assert normalize_hinglish("सीता") == "sita"
    assert normalize_hinglish("Aakriti") == "akriti"

    candidates = [
        {"id": "1", "name": "Akriti", "phone": "7004064280", "dob": "2026-08-15"},
        {"id": "2", "name": "Sita", "phone": "7004064280", "dob": "1999-04-10"},
    ]
    ranked = rank_patient_candidates(
        query_name="Aakriti",
        candidates=candidates,
        query_phone="7004064280",
    )
    assert ranked[0]["name"] == "Akriti"
    assert ranked[0]["match_score"] > ranked[1]["match_score"]


def test_queue_and_idempotent_readback(monkeypatch):
    def fake_extractor(**_kwargs):
        return ExtractedCardData(
            child_name="Akriti",
            mother_name="Sita",
            phone="7004064280",
            dob="2026-08-15",
            gender="Female",
            doses=[ExtractedDose(vaccine_name="BCG", date_given="16/08/2026")],
        )

    monkeypatch.setattr("app.cards_router.extract_card_from_bytes", fake_extractor)

    client = TestClient(app)
    headers = _login(client, "9000000001", "demo-anm-password")

    up = client.post(
        "/cards/extract",
        headers=headers,
        files={"file": ("card.jpg", b"bytes", "image/jpeg")},
    )
    card_id = up.json()["id"]

    client.put(
        f"/cards/{card_id}/review",
        headers=headers,
        json={
            "child_name": "Akriti",
            "mother_name": "Sita",
            "phone": "7004064280",
            "dob": "2026-08-15",
            "gender": "Female",
            "doses": [{"vaccine_name": "BCG", "date_given": "16/08/2026"}],
            "sync_to_sheets": False,
        },
    )

    q1 = client.get("/queue/next", headers=headers)
    assert q1.status_code == 200
    assert q1.json()["remaining"] == 1
    assert q1.json()["next_card"]["child_name"] == "Akriti"

    c1 = client.post(
        f"/queue/{card_id}/confirm-saved",
        headers=headers,
        json={
            "saved_name": "Akriti",
            "saved_vaccines": ["Bacillus Calmette Guerin (BCG)"],
            "saved_date": "16/08/2026",
        },
    )
    assert c1.status_code == 200
    assert c1.json()["already_confirmed"] is False

    # Retry must be idempotent (no duplicate entry)
    c2 = client.post(
        f"/queue/{card_id}/confirm-saved",
        headers=headers,
        json={
            "saved_name": "Akriti",
            "saved_vaccines": ["Bacillus Calmette Guerin (BCG)"],
            "saved_date": "16/08/2026",
        },
    )
    assert c2.status_code == 200
    assert c2.json()["already_confirmed"] is True

    q2 = client.get("/queue/next", headers=headers)
    assert q2.json()["remaining"] == 0
