# Phase 1 Summary (01-01)

## What Was Built
- **GSD Planning:** `.planning/PROJECT.md`, `REQUIREMENTS.md`, `ROADMAP.md`, `STATE.md`, `config.json`, and `phases/01-foundation/01-01-PLAN.md`.
- **Backend (`backend/`):**
  - `app/config.py`: Pydantic settings with `LIVE_UWIN_ENABLED=false` and Neon/Postgres URL normalization.
  - `app/logging_utils.py`: `mask_name()` and `mask_phone()` PII masking helpers.
  - `app/models.py` + `alembic/`: `users` table (`id`, `name`, `phone`, `role`, `area`, `password_hash`, `is_active`, `created_at`).
  - `app/auth.py`: PBKDF2-SHA256 password hashing, JWT issuance/verification, `get_current_user`, and `require_role`.
  - `app/seed.py`: Idempotent fake demo accounts (1 ANM, 2 ASHAs).
  - `app/main.py`: `GET /health`, `POST /auth/login`, `GET /auth/me`, `GET /anm/ping`, `GET /asha/ping`.
  - `tests/test_phase1.py`: 5 tests covering `/health`, ANM/ASHA login, 403 role enforcement, invalid login, and PII masking.
- **Web (`web/`):** Vite + React + TypeScript login screen with demo quick-fill buttons and role-gated ANM/ASHA placeholder views.
- **Infra:** `backend/Dockerfile`, `docker-compose.yml`, `.github/workflows/ci.yml`, `render.yaml`, and `docs/runbook.md`.

## Verification
- `backend/.venv/Scripts/pytest.exe -v`: **5 passed**.
- `web`: `npm run build` (`tsc && vite build`): **passed**.
