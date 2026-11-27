# Installation

## Backend

Python 3.11+:

```bash
cd backend
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
pip install -e ".[test]"
uvicorn app.main:app --reload
```

The local SQLite database is initialized on service startup. Configure `DATABASE_URL`, `CORS_ORIGINS`, `REPOSITORY_ROOT` and `OTLP_MAX_PAYLOAD_BYTES` through environment variables.

## Frontend

Node.js 20+:

```bash
cd frontend
npm install
npm run dev
```

Optional `VITE_API_BASE_URL` defaults to `http://localhost:8000`.

## Docker

```bash
docker compose up --build
```

Frontend: `http://localhost:8080`; API docs: `http://localhost:8000/docs`. For container-side Git analysis, place authorized repositories in the local `repositories/` directory, mounted read-only.
