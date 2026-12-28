# Sahayika

Assistant for ANM and ASHA health workers in Bihar to reduce time and errors from paper vaccination cards to saved U-WIN entries and follow-up tracking.

## Repo Layout
- `backend/` — FastAPI + Pydantic + SQLAlchemy + Alembic API
- `web/` — React (Vite + TypeScript) portal for ANM and ASHA
- `extension/` — Chrome Extension (Manifest V3, TypeScript) with floating ANM mascot *(Phase 2)*
- `mock-uwin/` — Mock U-WIN web app with fake patients *(Phase 2)*
- `evals/` — Synthetic evaluation cases and `report.md` *(Phase 3+)*
- `docs/` — Discovery notes, architecture, runbook, known limitations

## Quick Start (Phase 1–2)
See [docs/runbook.md](docs/runbook.md) or run:
- Backend: `cd backend && .\.venv\Scripts\uvicorn.exe app.main:app --reload`
- Web Portal: `cd web && npm install && npm run dev`
- Mock U-WIN: `cd mock-uwin && npm install && npm run dev` (http://localhost:5174)
- Extension: `cd extension && npm install && npm run build`, then load `extension/dist` in `chrome://extensions`
- Docker: `docker compose up --build`
