"""Phase 1 tests: /health, login, role enforcement, and PII masking."""

import os
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

os.environ["APP_ENV"] = "test"
os.environ["DATABASE_URL"] = "sqlite:///./test_sahayika.db"
os.environ["JWT_SECRET"] = "test-secret-key"

from app.database import Base, get_db  # noqa: E402
from app.logging_utils import mask_name, mask_phone  # noqa: E402
from app.main import app  # noqa: E402
from app.seed import seed_demo_users  # noqa: E402

TEST_DB_URL = "sqlite:///./test_sahayika.db"
test_engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)


def override_get_db() -> Generator[Session, None, None]:
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_database():
    app.dependency_overrides[get_db] = override_get_db
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    with TestingSessionLocal() as db:
        seed_demo_users(db)
    yield
    Base.metadata.drop_all(bind=test_engine)


def test_health_endpoint():
    client = TestClient(app)
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["database"] == "ok"
    assert data["live_uwin_enabled"] is False


def test_anm_login_and_role_enforcement():
    client = TestClient(app)
    login_resp = client.post(
        "/auth/login",
        json={"phone": "9000000001", "password": "demo-anm-password"},
    )
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    me_resp = client.get("/auth/me", headers=headers)
    assert me_resp.status_code == 200
    assert me_resp.json()["role"] == "anm"

    assert client.get("/anm/ping", headers=headers).status_code == 200
    assert client.get("/asha/ping", headers=headers).status_code == 403


def test_asha_login_and_role_enforcement():
    client = TestClient(app)
    login_resp = client.post(
        "/auth/login",
        json={"phone": "9000000002", "password": "demo-asha-password"},
    )
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    assert client.get("/asha/ping", headers=headers).status_code == 200
    assert client.get("/anm/ping", headers=headers).status_code == 403


def test_invalid_login_rejected():
    client = TestClient(app)
    resp = client.post(
        "/auth/login",
        json={"phone": "9000000001", "password": "wrong-password"},
    )
    assert resp.status_code == 401


def test_pii_masking():
    assert mask_phone("9876543210") == "********10"
    assert mask_phone(None) == "***"
    assert mask_name("Sunita Devi") == "S*** D***"
    assert mask_name("") == "***"
