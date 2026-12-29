"""Google Sheets sync via OAuth credentials with safe local mock fallback."""

import json
from datetime import datetime, timezone

from app.config import get_settings
from app.logging_utils import get_logger, mask_name, mask_phone

logger = get_logger("sahayika.sheets")


def sync_card_to_sheets(row_payload: dict) -> dict[str, str]:
    """Append a reviewed card summary row to Google Sheets (or mock-sync locally)."""
    settings = get_settings()
    values = [
        datetime.now(timezone.utc).isoformat(),
        str(row_payload.get("card_id", "")),
        row_payload.get("child_name", ""),
        row_payload.get("mother_name", ""),
        row_payload.get("phone", ""),
        row_payload.get("dob", ""),
        ", ".join(
            f"{d['vaccine_name']} ({d.get('date_given', '')})"
            for d in row_payload.get("doses", [])
        ),
        row_payload.get("status", "reviewed"),
    ]

    if not settings.google_sheets_spreadsheet_id or not settings.google_oauth_token_json:
        logger.info(
            "Sheets OAuth not configured; mock-synced card_id=%s child=%s phone=%s",
            row_payload.get("card_id"),
            mask_name(row_payload.get("child_name")),
            mask_phone(row_payload.get("phone")),
        )
        return {
            "sync_status": "mock_synced",
            "detail": "Google Sheets OAuth not configured; row logged locally.",
        }

    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

    token_info = json.loads(settings.google_oauth_token_json)
    creds = Credentials.from_authorized_user_info(
        token_info, scopes=["https://www.googleapis.com/auth/spreadsheets"]
    )
    service = build("sheets", "v4", credentials=creds)
    service.spreadsheets().values().append(
        spreadsheetId=settings.google_sheets_spreadsheet_id,
        range="Sheet1!A:H",
        valueInputOption="USER_ENTERED",
        body={"values": [values]},
    ).execute()

    logger.info("Synced card_id=%s to Google Sheets", row_payload.get("card_id"))
    return {"sync_status": "synced", "detail": "Appended row to Google Sheets."}
