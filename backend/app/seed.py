"""Seed fake demo ANM and ASHA accounts for local development and testing."""

from sqlalchemy.orm import Session

from app.auth import hash_password
from app.database import Base, SessionLocal, engine
from app.logging_utils import get_logger, mask_name, mask_phone
from app.models import User, UserRole

logger = get_logger("sahayika.seed")

DEMO_USERS = [
    {
        "name": "Sunita Devi (Demo ANM)",
        "phone": "9000000001",
        "role": UserRole.ANM.value,
        "area": "CHC Konch - Sector A",
        "password": "demo-anm-password",
    },
    {
        "name": "Meena Kumari (Demo ASHA)",
        "phone": "9000000002",
        "role": UserRole.ASHA.value,
        "area": "Konch Ward 1",
        "password": "demo-asha-password",
    },
    {
        "name": "Kavita Devi (Demo ASHA)",
        "phone": "9000000003",
        "role": UserRole.ASHA.value,
        "area": "Konch Ward 2",
        "password": "demo-asha-password",
    },
]


def seed_demo_users(db: Session) -> int:
    """Insert demo users if they do not already exist. Returns count created."""
    created = 0
    for entry in DEMO_USERS:
        existing = db.query(User).filter(User.phone == entry["phone"]).first()
        if existing is not None:
            continue
        user = User(
            name=entry["name"],
            phone=entry["phone"],
            role=entry["role"],
            area=entry["area"],
            password_hash=hash_password(entry["password"]),
        )
        db.add(user)
        created += 1
        logger.info(
            "Seeded demo user role=%s name=%s phone=%s",
            entry["role"],
            mask_name(entry["name"]),
            mask_phone(entry["phone"]),
        )
    if created:
        db.commit()
    return created


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        count = seed_demo_users(session)
        logger.info("Seed complete: %d new demo user(s) added", count)
