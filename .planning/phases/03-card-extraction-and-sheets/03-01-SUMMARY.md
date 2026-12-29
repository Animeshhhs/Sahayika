# Phase 3 Summary (03-01)

## What Was Built
- **Deterministic Schedule Rules (`backend/app/schedule_rules.py`):** Official Bihar/UIP vaccine schedule (`Birth` through `16 years` + `Vit-A-3..9`), `normalize_vaccine_name()`, `flag_missing_birth_doses()`, and `compute_due_dates()`.
- **Database (`backend/app/models.py`, `0002_create_cards_and_doses.py`):** `patients`, `cards`, and `doses` tables.
- **Gemini Extraction (`backend/app/card_extractor.py`):** `google-genai` structured JSON extractor with missing-field & missing-birth-dose flags, plus a safe local fallback when `GEMINI_API_KEY` is unset.
- **Google Sheets Sync (`backend/app/sheets_sync.py`):** OAuth2 `google-api-python-client` row append with local mock-sync fallback when OAuth credentials are unset.
- **API (`backend/app/cards_router.py`):** `POST /cards/extract`, `GET /cards`, `PUT /cards/{card_id}/review` (ANM-only).
- **Web UI (`web/src/AnmCardsPanel.tsx`):** ANM card photo upload, flagged-field highlights, missing-birth-dose warning, editable review form, and Sheets sync.
- **First Evals (`evals/cases_phase3.json`, `evals/run_eval.py`, `evals/report.md`):** 15 baseline cases -> **15/15 (100.0%)**.

## Verification
- `alembic upgrade head`: **passed** (`0001_create_users` + `0002_create_cards_and_doses`).
- `pytest -v`: **10 passed**.
- `web`: `npm run build`: **passed**.
- `evals/run_eval.py`: **15/15 (100.0%)**.
