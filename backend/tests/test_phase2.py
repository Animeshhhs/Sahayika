"""Phase 2 tests: extension search intent parsing and ANM role enforcement."""

import os
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

os.environ["APP_ENV"] = "test"
os.environ["DATABASE_URL"] = "sqlite:///./test_sahayika_p2.db"
os.environ["JWT_SECRET"] = "test-secret-key"

from app.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.seed import seed_demo_users  # noqa: E402

TEST_DB_URL = "sqlite:///./test_sahayika_p2.db"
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


def test_extension_interpret_mobile_and_name():
    client = TestClient(app)
    headers = _login(client, "9000000001", "demo-anm-password")

    r1 = client.post(
        "/extension/interpret",
        headers=headers,
        json={"message": "search 7004064280"},
    )
    assert r1.status_code == 200
    d1 = r1.json()
    assert d1["status"] == "action_required"
    assert d1["data"]["action"] == "uwin_search"
    assert d1["data"]["searchBy"] == "Mobile"
    assert d1["data"]["query"] == "7004064280"

    r2 = client.post(
        "/extension/interpret",
        headers=headers,
        json={"message": "find Akriti"},
    )
    assert r2.status_code == 200
    d2 = r2.json()
    assert d2["data"]["searchBy"] == "Name"
    assert d2["data"]["query"] == "Akriti"


def test_extension_interpret_blocks_asha():
    client = TestClient(app)
    headers = _login(client, "9000000002", "demo-asha-password")

    resp = client.post(
        "/extension/interpret",
        headers=headers,
        json={"message": "find Akriti"},
    )
    assert resp.status_code == 403
