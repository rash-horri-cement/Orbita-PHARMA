from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
SITE_ID = "site-demo-001"

def test_health_declares_demo_mode():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["meta"]["dataMode"] == "synthetic"
    assert body["meta"]["demoOnly"] is True

def test_site_and_overview_are_available():
    sites = client.get("/api/v1/sites").json()["data"]
    assert sites[0]["id"] == SITE_ID
    overview = client.get(f"/api/v1/sites/{SITE_ID}/overview")
    assert overview.status_code == 200
    assert overview.json()["meta"]["isSynthetic"] is True

def test_equipment_filter_is_applied():
    response = client.get(f"/api/v1/sites/{SITE_ID}/equipment", params={"line_id": "line-solid-01"})
    assert response.status_code == 200
    assert len(response.json()["data"]) == 2

def test_event_severity_filter_is_applied():
    response = client.get(f"/api/v1/sites/{SITE_ID}/events", params={"severity": "warning"})
    assert response.status_code == 200
    assert all(item["severity"] == "warning" for item in response.json()["data"])

def test_unknown_site_is_not_exposed():
    response = client.get("/api/v1/sites/another-site/lines")
    assert response.status_code == 404

def test_api_is_read_only():
    response = client.post(f"/api/v1/sites/{SITE_ID}/equipment", json={"state": "running"})
    assert response.status_code == 405

def test_operations_workflow_joins_events_to_equipment_context():
    response = client.get(f"/api/v1/sites/{SITE_ID}/workflows/operations")
    assert response.status_code == 200
    body = response.json()
    assert body["meta"]["isSynthetic"] is True
    items = body["data"]
    assert len(items) == 2
    assert all(item["isSynthetic"] and item["readOnly"] for item in items)
    coating = next(item for item in items if item["event"]["id"] == "evt-001")
    assert coating["equipment"]["assetCode"] == "COT-002"
    assert coating["line"]["code"] == "SD-L02"
    assert coating["area"]["code"] == "solid_dose"
    assert coating["recommendedTeam"] == "Production"


def test_operations_workflow_rejects_unknown_site():
    response = client.get("/api/v1/sites/unknown-site/workflows/operations")
    assert response.status_code == 404

