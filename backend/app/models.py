"""Database models for Phase 1."""

from datetime import datetime, timezone
from enum import Enum
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class UserRole(str, Enum):
    """Supported worker roles enforced by the backend."""

    ANM = "anm"
    ASHA = "asha"


class User(Base):
    """ANM or ASHA worker account."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    phone: Mapped[str] = mapped_column(String(20), unique=True, index=True, nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    area: Mapped[str] = mapped_column(String(120), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(256), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class Patient(Base):
    """Child beneficiary record."""

    __tablename__ = "patients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    child_name: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    mother_name: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    father_name: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    phone: Mapped[str] = mapped_column(String(20), default="", index=True, nullable=False)
    dob: Mapped[str] = mapped_column(String(20), default="", nullable=False)
    gender: Mapped[str] = mapped_column(String(20), default="", nullable=False)
    area: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    asha_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class VaccineCard(Base):
    """Uploaded vaccine card photo and its extracted/reviewed state."""

    __tablename__ = "cards"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    uploaded_by_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id"), nullable=False
    )
    patient_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("patients.id"), nullable=True
    )
    image_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(
        String(30), default="needs_review", nullable=False, index=True
    )
    extracted_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    flagged_fields_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    sheets_synced: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    uwin_entered: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    uwin_readback_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    doses: Mapped[list["VaccineDose"]] = relationship(
        back_populates="card", cascade="all, delete-orphan"
    )


class VaccineDose(Base):
    """Individual vaccine dose extracted from a card or verified by an ANM."""

    __tablename__ = "doses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    card_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("cards.id", ondelete="CASCADE"), nullable=False
    )
    patient_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("patients.id"), nullable=True
    )
    vaccine_name: Mapped[str] = mapped_column(String(80), nullable=False)
    date_given: Mapped[str] = mapped_column(String(20), default="", nullable=False)
    verified_by_anm: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    card: Mapped[VaccineCard] = relationship(back_populates="doses")
