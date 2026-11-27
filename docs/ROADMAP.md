# Roadmap

## Implemented foundation
- [x] FastAPI API and SQLAlchemy persistence.
- [x] OTLP JSON ingestion, duplicate span protection, trace list and detail.
- [x] Project create/list and local Git repository registration/list APIs.
- [x] React dashboard, trace explorer, project creation, repository registration and source-history views.
- [x] Initial Docker Compose deployment and backend tests.

## Next
- [ ] Run backend/frontend builds in CI and add broader tests.
- [ ] Add Alembic schema migrations and retention enforcement.
- [ ] Add auth and access controls before shared deployments.
- [ ] Add OTLP protobuf support, payload validation and richer telemetry filtering.
- [ ] Build evidence ledger/investigation workflows with explicit provenance.
- [ ] Correlate deployment metadata and runtime symbols only when instrumentation proves the link.
