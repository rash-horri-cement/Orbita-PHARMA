from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
SITE_ID = "site-demo-001"

def test_health_declares_demo_mode():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["meta"]["dataMode"] == "synthetic"
    assert body["data"]["demoOnly"] is True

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
