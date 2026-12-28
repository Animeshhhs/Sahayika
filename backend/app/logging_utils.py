"""Logging helpers that mask PII (names and phone numbers)."""

import logging


def mask_phone(phone: str | None) -> str:
    """Keep only the last 2 digits of a phone number for safe logging."""
    if not phone:
        return "***"
    digits = "".join(ch for ch in phone if ch.isdigit())
    if len(digits) <= 2:
        return "***"
    return f"{'*' * (len(digits) - 2)}{digits[-2:]}"


def mask_name(name: str | None) -> str:
    """Keep only the first character of each word in a name."""
    if not name or not name.strip():
        return "***"
    parts = name.strip().split()
    return " ".join(f"{part[0]}***" for part in parts)


def get_logger(name: str) -> logging.Logger:
    """Return a configured standard logger."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger
