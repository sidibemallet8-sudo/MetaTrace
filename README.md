# META TRACE

**UNDERSTAND EVERY ACTION. PROVE EVERY CAUSE.**

Evidence-oriented observability foundation for connecting observed runtime behavior with source and software changes. This is an early self-hosted MVP, not a finished production product.

## Run locally

Backend requires Python 3.11+:

```bash
cd backend
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
pip install -e ".[test]"
uvicorn app.main:app --reload
```

Frontend requires Node.js 20+:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`; API docs: `http://localhost:8000/docs`. Alternatively, run `docker compose up --build` and open `http://localhost:8080`.

## Current features

- OTLP HTTP JSON ingestion at `POST /api/v1/otlp/v1/traces`, payload size limit and duplicate span protection.
- SQLAlchemy-backed local trace/span persistence and trace list/detail endpoints.
- Project creation/listing and local Git repository registration/listing.
- Read-only repository files, Python AST and basic JS/TS symbol inspection, and Git commit history.
- API-backed React dashboard, trace detail, project and repository management screens.
- Docker Compose local deployment and initial backend tests.

Set `DATABASE_URL`, `CORS_ORIGINS`, `REPOSITORY_ROOT`, and `OTLP_MAX_PAYLOAD_BYTES` in the environment. Repository paths must resolve beneath `REPOSITORY_ROOT`. The Compose setup mounts `./repositories` read-only into the API container.

## Limitations and evidence discipline

OTLP protobuf, authentication/multi-tenancy, schema migrations, retention enforcement, a full investigation/evidence ledger, deployment metadata and runtime-to-function correlation remain unimplemented. Static symbols do not prove execution; a nearby commit does not prove cause. Do not expose this unauthenticated MVP to untrusted networks. Redact sensitive telemetry before ingestion.

See [installation](docs/INSTALLATION.md), [security](docs/SECURITY.md), [data model](docs/DATA_MODEL.md), and [roadmap](docs/ROADMAP.md).

## License

See [LICENSE](LICENSE). All rights are reserved; written authorization is required for use.
