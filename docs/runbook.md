# Sahayika Runbook (Phase 1)

## 1. Local Backend (Python / SQLite)
```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest -v
uvicorn app.main:app --reload
```
- Health check: http://localhost:8000/health
- Swagger docs: http://localhost:8000/docs

## 2. Local Frontend (React)
```powershell
cd web
npm install
npm run dev
```
- Open http://localhost:5173
- Use the **Demo ANM** or **Demo ASHA** quick-fill buttons to test role-based login.

## 3. Docker Compose (Backend + Postgres)
```powershell
docker compose up --build
```

## 4. Connecting Neon PostgreSQL (Optional in Phase 1)
Set `DATABASE_URL` in `backend/.env` to your Neon connection string, then run:
```powershell
cd backend
alembic upgrade head
python -m app.seed
```
