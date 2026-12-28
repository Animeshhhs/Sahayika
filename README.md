# Sahayika

Assistant for ANM and ASHA health workers in Bihar to reduce time and errors from paper vaccination cards to saved U-WIN entries and follow-up tracking.

## Repo Layout
- `backend/` — FastAPI + Pydantic + SQLAlchemy + Alembic API
- `web/` — React (Vite + TypeScript) portal for ANM and ASHA
- `extension/` — Chrome Extension (Manifest V3, TypeScript) *(Phase 2)*
- `mock-uwin/` — Mock U-WIN web app with fake patients *(Phase 2)*
- `evals/` — Synthetic evaluation cases and `report.md` *(Phase 3+)*
- `docs/` — Discovery notes, architecture, runbook, known limitations

## Quick Start (Phase 1)
See [docs/runbook.md](docs/runbook.md) or run:
- Backend: `cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload`
- Frontend: `cd web && npm install && npm run dev`
- Docker: `docker compose up --build`
