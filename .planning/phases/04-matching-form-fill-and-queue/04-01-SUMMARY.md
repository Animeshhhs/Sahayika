# Phase 4 Summary (04-01)

## What Was Built
- **Hindi/Hinglish Name Matcher (`backend/app/name_matcher.py`):** Uses `indic-transliteration` (Devanagari -> Latin) + Hinglish phonetic folding + `rapidfuzz` `WRatio` + phone/DOB bonuses (`pg_trgm` `similarity()` pre-filter on PostgreSQL).
- **Queue & Read-Back API (`backend/app/queue_router.py`, `0003_add_uwin_readback.py`):**
  - `POST /patients/match`: Ranks candidates for messy names/phones.
  - `GET /queue/next`: Returns reviewed cards not yet entered into U-WIN.
  - `POST /queue/{card_id}/confirm-saved`: Verifies read-back from U-WIN and marks `entered_uwin` idempotently (no duplicate entries on retry).
- **Mock U-WIN (`mock-uwin/src/App.tsx`):** Added `Member Verification` -> `Member Vaccination` (`LGD Village`, `Health Village`, `LGD Ward`, `Current`/`Previous` tabs, vaccine checkboxes, date input) -> `REVIEW VACCINATION DETAILS` (`Vaccinate Member`) -> `Member Vaccinated Successfully`.
- **Extension (`extension/src/uwinDom.ts`, `content.ts`):** Added fuzzy match scoring, **Next in Queue**, **Fill Form** (never auto-clicks `Vaccinate Member`), and **Read Back Saved** verification.

## Verification
- `alembic upgrade head`: **passed** (`0001` -> `0002` -> `0003`).
- `pytest -v`: **12 passed**.
- `mock-uwin`: `npm run build`: **passed**.
- `extension`: `npm run build`: **passed**.
