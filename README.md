# Toolbox 2.0

Monorepo with:

- `frontend/` (SvelteKit, Vite on port `3000`)
- `backend/` (FastAPI on port `8000`)
- Docker services for backend dependencies (Postgres, Redis, Mailhog)

## Prerequisites

- Windows PowerShell
- Docker Desktop running
- Node.js + npm
- Python 3.11+ and Poetry

## Start Everything (Single Command)

From repo root:

```powershell
npm run dev:all
```

What this command does:

1. Ensures `backend/.env` exists (creates a local dev default if missing)
2. Starts Docker services for backend dependencies
3. Installs backend dependencies with Poetry
4. Runs backend DB migrations and seed script
5. Starts backend server (`http://localhost:8000`)
6. Installs frontend dependencies if needed
7. Starts frontend server (`http://localhost:3000`)

Endpoints:

- Frontend: `http://localhost:3000`
- Backend: `http://localhost:8000`
- API docs: `http://localhost:8000/docs`

## Notes

- If `6379` is already used on your machine, the launcher skips Docker Redis and uses the existing Redis service.
- If Poetry is not available on `PATH`, install it first (or ensure it is installed in your user Python scripts path).

## Run Frontend Only

```powershell
cd frontend
npm run dev
```

## Run Backend Only

```powershell
cd backend
poetry install --no-root
poetry run alembic upgrade head
poetry run uvicorn toolbox.main:app --reload --host 0.0.0.0 --port 8000
```
