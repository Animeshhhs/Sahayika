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

## 4. Connecting Neon PostgreSQL (Optional)
Set `DATABASE_URL` in `backend/.env` to your Neon connection string, then run:
```powershell
cd backend
.\.venv\Scripts\alembic.exe upgrade head
.\.venv\Scripts\python.exe -m app.seed
```

## 5. Phase 2 — Mock U-WIN & Chrome Extension
1. Start the backend (`uvicorn app.main:app --reload` on port `8000`).
2. Start Mock U-WIN:
   ```powershell
   cd mock-uwin
   npm install
   npm run dev
   ```
   Open http://localhost:5174.
3. Build the Chrome extension:
   ```powershell
   cd extension
   npm install
   npm run build
   ```
4. Open `chrome://extensions`, turn on **Developer mode**, click **Load unpacked**, and select `Sahayika/extension/dist`.
5. Refresh http://localhost:5174 — click the blue **S** mascot in the bottom-right, click **Fill Demo ANM** → **Sign In**, then type `"find Akriti"` or `"search 7004064280"`.
Set `DATABASE_URL` in `backend/.env` to your Neon connection string, then run:
```powershell
cd backend
alembic upgrade head
python -m app.seed
```
