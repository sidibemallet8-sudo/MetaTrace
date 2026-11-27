import json
import os
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import select, desc
from sqlalchemy.orm import Session
from app.core.config import settings
from app.database import SessionLocal, init_db
from app.models import Project, Repository, Trace, Span
from app.engines.otlp import ingest_otlp_json
from app.engines.git_code import safe_repository_path, list_files, symbols, commits

app = FastAPI(title="META TRACE API", version="0.1.0", description="Evidence-driven software intelligence. No evidence, no conclusion.")
app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins, allow_credentials=False, allow_methods=["GET", "POST", "OPTIONS"], allow_headers=["Content-Type", "Authorization"])

@app.on_event("startup")
def startup() -> None:
    init_db()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class ProjectInput(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=4000)


class RepositoryInput(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    path: str = Field(min_length=1, max_length=500, description="Path relative to REPOSITORY_ROOT")
    project_id: int | None = None


@app.get("/health")
def health():
    return {"status": "ok", "service": "metatrace-api", "version": app.version}

@app.get("/api/v1/projects")
def list_projects(db: Session = Depends(get_db)):
    return [{"id": p.id, "name": p.name, "description": p.description, "created_at": p.created_at.isoformat()} for p in db.scalars(select(Project).order_by(Project.id))]

@app.post("/api/v1/projects", status_code=201)
def create_project(body: ProjectInput, db: Session = Depends(get_db)):
    name = body.name.strip()
    if db.scalar(select(Project).where(Project.name == name)):
        raise HTTPException(409, "Project name already exists")
    item = Project(name=name, description=body.description)
    db.add(item); db.commit(); db.refresh(item)
    return {"id": item.id, "name": item.name, "description": item.description}

@app.post("/api/v1/repositories", status_code=201)
def add_repository(body: RepositoryInput, db: Session = Depends(get_db)):
    try:
        path = safe_repository_path(settings.repository_root, body.path)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    if body.project_id is not None and db.get(Project, body.project_id) is None:
        raise HTTPException(404, "Project not found")
    item = Repository(name=body.name.strip(), path=str(path), project_id=body.project_id)
    db.add(item); db.commit(); db.refresh(item)
    return {"id": item.id, "name": item.name, "project_id": item.project_id}

@app.get("/api/v1/repositories")
def list_repositories(db: Session = Depends(get_db)):
    return [{"id": r.id, "name": r.name, "project_id": r.project_id} for r in db.scalars(select(Repository).order_by(Repository.id))]


def get_repository(repository_id: int, db: Session):
    repository = db.get(Repository, repository_id)
    if repository is None:
        raise HTTPException(404, "Repository not found")
    try:
        relative = os.path.relpath(repository.path, settings.repository_root)
        path = safe_repository_path(settings.repository_root, relative)
    except ValueError as exc:
        raise HTTPException(400, "Registered repository is no longer available under configured root") from exc
    return path

@app.get("/api/v1/repositories/{repository_id}/files")
def repository_files(repository_id: int, db: Session = Depends(get_db)):
    return {"files": list_files(get_repository(repository_id, db))}

@app.get("/api/v1/repositories/{repository_id}/symbols")
def repository_symbols(repository_id: int, db: Session = Depends(get_db)):
    path = get_repository(repository_id, db)
    return {"symbols": [symbol for rel in list_files(path) for symbol in symbols(path, rel)]}

@app.get("/api/v1/repositories/{repository_id}/commits")
def repository_commits(repository_id: int, limit: int = 30, db: Session = Depends(get_db)):
    return {"commits": commits(get_repository(repository_id, db), limit)}

@app.post("/api/v1/otlp/v1/traces")
async def receive_otlp(request: Request, db: Session = Depends(get_db)):
    content_type = request.headers.get("content-type", "").split(";")[0].strip().lower()
    if content_type != "application/json":
        raise HTTPException(415, "This endpoint currently supports OTLP JSON only")
    body = await request.body()
    if len(body) > settings.otlp_max_payload_bytes:
        raise HTTPException(413, "OTLP payload exceeds configured size limit")
    try:
        payload = json.loads(body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise HTTPException(400, "Malformed OTLP JSON")
    if not isinstance(payload, dict):
        raise HTTPException(400, "OTLP payload must be a JSON object")
    return {"accepted_spans": ingest_otlp_json(payload, db)}

@app.get("/api/v1/traces")
def list_traces(limit: int = 50, offset: int = 0, db: Session = Depends(get_db)):
    limit, offset = min(max(limit, 1), 200), max(offset, 0)
    rows = db.scalars(select(Trace).order_by(desc(Trace.started_at)).offset(offset).limit(limit))
    return {"items": [{"trace_id": t.id, "service_name": t.service_name, "started_at": t.started_at.isoformat() if t.started_at else None, "span_count": t.span_count, "error_count": t.error_count} for t in rows], "limit": limit, "offset": offset}

@app.get("/api/v1/traces/{trace_id}")
def trace_detail(trace_id: str, db: Session = Depends(get_db)):
    trace = db.get(Trace, trace_id.lower())
    if trace is None:
        raise HTTPException(404, "Trace not found")
    spans = db.scalars(select(Span).where(Span.trace_id == trace.id).order_by(Span.start_time, Span.id))
    return {"trace_id": trace.id, "service_name": trace.service_name, "started_at": trace.started_at.isoformat() if trace.started_at else None, "span_count": trace.span_count, "error_count": trace.error_count, "spans": [{"span_id": s.span_id, "parent_span_id": s.parent_span_id, "service_name": s.service_name, "name": s.name, "kind": s.kind, "start_time": s.start_time.isoformat() if s.start_time else None, "end_time": s.end_time.isoformat() if s.end_time else None, "status_code": s.status_code, "attributes": json.loads(s.attributes_json), "events": json.loads(s.events_json)} for s in spans]}
