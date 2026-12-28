# Requirements: Sahayika

## Phase 1: Foundation, Auth, CI & Deploy
- **FND-01:** Repo layout (`backend/`, `web/`, `extension/`, `mock-uwin/`, `evals/`, `docs/`) with `.gitignore` and `.env.example`.
- **FND-02:** FastAPI backend with `GET /health` returning service status and DB connectivity.
- **FND-03:** Role-based authentication (`anm`, `asha`) with `POST /auth/login` (JWT) and `GET /auth/me`, backed by SQLAlchemy + Alembic `users` table.
- **FND-04:** Masked logging helper so names and phone numbers are never printed raw in logs.
- **FND-05:** React (`web/`) login page and role-gated placeholder views for ANM and ASHA.
- **FND-06:** Automated `pytest` suite covering `/health`, login, role enforcement, and log masking.
- **FND-07:** `backend/Dockerfile`, `docker-compose.yml`, `.github/workflows/ci.yml`, and `render.yaml`.

## Future Phases (High-Level)
- **Phase 2:** Mock U-WIN site (modeled on real U-WIN screens), Manifest V3 TypeScript extension with floating mascot, real-time patient search via U-WIN's `Search By` + `Search Members` (phone/name).
- **Phase 3:** Vaccine card photo upload (web + extension chat panel), Gemini extraction, review UI, database persistence, Google Sheets sync, first eval score.
- **Phase 4:** Hindi/Hinglish name matching (RapidFuzz + indic-transliteration + `pg_trgm`), form filling, record queue.
- **Phase 5:** Multi-agent orchestrator + sub-agents (patient, entry, follow-up), 4-step ReAct loop, role-filtered dispatcher, guardrails, observability traces, single-agent baseline, 50+ evals in `evals/report.md`.
- **Phase 6:** ASHA portal (own families, deterministic due list, SMS draft approval, visit marking, payment summary for ANM verification).
