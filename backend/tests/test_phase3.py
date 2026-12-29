"""Phase 3 tests: schedule rules, card extraction, review, DB, and Sheets sync."""

import os
from collections.abc import Generator
from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

os.environ["APP_ENV"] = "test"
os.environ["DATABASE_URL"] = "sqlite:///./test_sahayika_p3.db"
os.environ["JWT_SECRET"] = "test-secret-key"

from app.card_extractor import ExtractedCardData, ExtractedDose  # noqa: E402
from app.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.schedule_rules import compute_due_dates, flag_missing_birth_doses  # noqa: E402
from app.seed import seed_demo_users  # noqa: E402

TEST_DB_URL = "sqlite:///./test_sahayika_p3.db"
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


def test_schedule_rules_and_birth_dose_flag():
    missing = flag_missing_birth_doses(["OPV-0", "bcg"])
    assert missing == ["Hep B"]

    schedule = compute_due_dates(date(2026, 1, 1))
    assert schedule[0]["age_group"] == "Birth"
    assert schedule[0]["due_date"] == "2026-01-01"
    assert schedule[1]["age_group"] == "6 weeks"
    assert schedule[1]["due_date"] == "2026-02-12"


def test_card_upload_review_and_sheets_sync(monkeypatch):
    def fake_extractor(**_kwargs):
        return ExtractedCardData(
            child_name="Kunal",
            mother_name="Sita",
            phone="9852318809",
            dob="2026-07-01",
            gender="Male",
            doses=[
                ExtractedDose(vaccine_name="BCG", date_given="04/07/2026"),
                ExtractedDose(vaccine_name="OPV-0", date_given="04/07/2026"),
            ],
            flagged_fields=["missing_birth_doses"],
            extractor_mode="mock_test",
        )

    monkeypatch.setattr("app.cards_router.extract_card_from_bytes", fake_extractor)

    client = TestClient(app)
    headers = _login(client, "9000000001", "demo-anm-password")

    upload_resp = client.post(
        "/cards/extract",
        headers=headers,
        files={"file": ("card.jpg", b"fake-image-bytes", "image/jpeg")},
    )
    assert upload_resp.status_code == 200
    card = upload_resp.json()
    assert card["child_name"] == "Kunal"
    assert card["status"] == "needs_review"
    assert card["missing_birth_doses"] == ["Hep B"]

    review_resp = client.put(
        f"/cards/{card['id']}/review",
        headers=headers,
        json={
            "child_name": "Kunal",
            "mother_name": "Sita",
            "father_name": "Siddharth",
            "phone": "9852318809",
            "dob": "2026-07-01",
            "gender": "Male",
            "doses": [
                {"vaccine_name": "BCG", "date_given": "04/07/2026"},
                {"vaccine_name": "OPV-0", "date_given": "04/07/2026"},
                {"vaccine_name": "Hep B", "date_given": "04/07/2026"},
            ],
            "sync_to_sheets": True,
        },
    )
    assert review_resp.status_code == 200
    reviewed = review_resp.json()
    assert reviewed["status"] == "reviewed"
    assert reviewed["sheets_synced"] is True
    assert reviewed["missing_birth_doses"] == []


def test_asha_blocked_from_card_upload():
    client = TestClient(app)
    headers = _login(client, "9000000002", "demo-asha-password")
    resp = client.post(
        "/cards/extract",
        headers=headers,
        files={"file": ("card.jpg", b"fake-bytes", "image/jpeg")},
    )
    assert resp.status_code == 403
