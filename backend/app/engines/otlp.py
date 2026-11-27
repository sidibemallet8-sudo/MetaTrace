import json
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import Span, Trace


def _attrs(items: list) -> dict:
    result = {}
    for item in items or []:
        if not isinstance(item, dict) or not item.get("key"):
            continue
        value = item.get("value") or {}
        if not isinstance(value, dict):
            continue
        for tag in ("stringValue", "boolValue", "intValue", "doubleValue"):
            if tag in value:
                result[item["key"]] = value[tag]
                break
        if "arrayValue" in value:
            result[item["key"]] = [v.get("stringValue", v.get("intValue", v.get("boolValue"))) for v in value["arrayValue"].get("values", [])]
    return result


def _time(value) -> datetime | None:
    try:
        return datetime.fromtimestamp(int(value) / 1_000_000_000, tz=timezone.utc)
    except (TypeError, ValueError, OSError, OverflowError):
        return None


def ingest_otlp_json(payload: dict, db: Session) -> int:
    inserted = 0
    for resource_group in payload.get("resourceSpans", []):
        if not isinstance(resource_group, dict):
            continue
        resource = _attrs((resource_group.get("resource") or {}).get("attributes", []))
        resource_service = str(resource.get("service.name", "unknown"))[:255]
        scopes = resource_group.get("scopeSpans", resource_group.get("instrumentationLibrarySpans", []))
        for scope in scopes:
            for raw in scope.get("spans", []):
                try:
                    trace_id = str(raw.get("traceId", "")).lower()
                    span_id = str(raw.get("spanId", "")).lower()
                    if len(trace_id) != 32 or len(span_id) != 16 or int(trace_id, 16) == 0 or int(span_id, 16) == 0:
                        continue
                    if db.scalar(select(Span.id).where(Span.trace_id == trace_id, Span.span_id == span_id)) is not None:
                        continue
                    attrs = _attrs(raw.get("attributes", []))
                    service = str(attrs.pop("service.name", resource_service))[:255]
                    start, end = _time(raw.get("startTimeUnixNano")), _time(raw.get("endTimeUnixNano"))
                    status_code = int((raw.get("status") or {}).get("code", 0))
                    trace = db.get(Trace, trace_id)
                    if trace is None:
                        trace = Trace(id=trace_id, service_name=service, started_at=start, span_count=0, error_count=0)
                        db.add(trace)
                        db.flush()
                    trace.span_count += 1
                    trace.error_count += int(status_code == 2)
                    if start and (trace.started_at is None or start < trace.started_at):
                        trace.started_at = start
                    db.add(Span(trace_id=trace_id, span_id=span_id, parent_span_id=str(raw.get("parentSpanId") or "").lower(), service_name=service, name=str(raw.get("name", "unnamed"))[:512], kind=int(raw.get("kind", 0)), start_time=start, end_time=end, status_code=status_code, attributes_json=json.dumps(attrs, ensure_ascii=False), events_json=json.dumps(raw.get("events", []), ensure_ascii=False)))
                    inserted += 1
                except (TypeError, ValueError, KeyError, AttributeError):
                    continue
    db.commit()
    return inserted
