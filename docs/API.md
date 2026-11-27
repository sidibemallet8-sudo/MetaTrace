# META TRACE

> Understand every action. Prove every cause.

## Quick Start

```bash
cp .env.example backend/.env
cd backend
python -m venv .venv
. .venv/bin/activate
pip install -e "."
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API

- `GET /health`
- `POST /api/v1/otlp/v1/traces`
- `GET /api/v1/traces`
- `GET /api/v1/traces/{trace_id}`
- `GET /api/v1/projects`
- `POST /api/v1/projects`
- `GET /api/v1/repositories`
- `POST /api/v1/repositories`
- `POST /api/v1/analyze/repository/{repository_id}`
