import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client

def test_health(client):
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json()['status'] == 'ok'

def test_otlp_ingestion_and_trace_detail(client):
    payload = {"resourceSpans": [{"resource": {"attributes": [{"key": "service.name", "value": {"stringValue": "checkout"}}]}, "scopeSpans": [{"spans": [{"traceId": "0123456789abcdef0123456789abcdef", "spanId": "0123456789abcdef", "name": "POST /payments", "startTimeUnixNano": "1760000000000000000", "endTimeUnixNano": "1760000000100000000", "status": {"code": 2}, "attributes": [{"key": "http.request.method", "value": {"stringValue": "POST"}}]}]}]}]}
    response = client.post('/api/v1/otlp/v1/traces', json=payload)
    assert response.status_code == 200
    assert response.json()['accepted_spans'] == 1
    detail = client.get('/api/v1/traces/0123456789abcdef0123456789abcdef')
    assert detail.status_code == 200
    assert detail.json()['spans'][0]['service_name'] == 'checkout'
    assert detail.json()['spans'][0]['attributes']['http.request.method'] == 'POST'

def test_otlp_rejects_bad_json(client):
    response = client.post('/api/v1/otlp/v1/traces', data='{bad', headers={'content-type': 'application/json'})
    assert response.status_code == 400

def test_otlp_deduplicates_span(client):
    payload = {"resourceSpans": [{"scopeSpans": [{"spans": [{"traceId": "1123456789abcdef0123456789abcdef", "spanId": "1123456789abcdef", "name": "op"}]}]}]}
    assert client.post('/api/v1/otlp/v1/traces', json=payload).json()['accepted_spans'] == 1
    assert client.post('/api/v1/otlp/v1/traces', json=payload).json()['accepted_spans'] == 0
