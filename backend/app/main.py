"""Orbita Pharma demo API. Synthetic data only; never use for GxP decisions."""
from __future__ import annotations

import os
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

DEMO_MODE = os.getenv("DEMO_MODE", "true").strip().lower() == "true"
if not DEMO_MODE:
    raise RuntimeError(
        "This backend build is demo-only. Production mode requires a reviewed "
        "OIDC implementation, database-backed authorization and security testing."
    )

app = FastAPI(
    title="Orbita Pharma Demo API",
    version="0.1.0",
    description="Local demonstrator API. All records are synthetic.",
    docs_url="/api/docs",
    redoc_url=None,
)
# Local demo only. Keep the allowed origin explicit; do not use wildcard credentials.
allowed_origins = [
    item.strip() for item in os.getenv(
        "CORS_ALLOWED_ORIGINS", "http://127.0.0.1:8000,http://localhost:8000,http://127.0.0.1:5500,http://localhost:5500"
    ).split(",") if item.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["Accept", "Content-Type"],
)

SITE = {
    "id": "site-demo-001",
    "code": "SITE-DEMO",
    "name": "Demonstration Pharmaceutical Plant",
    "timezone": "UTC",
    "isSynthetic": True,
}
AREAS = [
    {"code": "solid_dose", "name": "Solid Dose", "state": "running"},
    {"code": "liquids", "name": "Liquids", "state": "running"},
    {"code": "sterile_injectables", "name": "Sterile Injectables", "state": "idle"},
    {"code": "utilities", "name": "Utilities", "state": "running"},
]
LINES = [
    {"id": "line-solid-01", "areaCode": "solid_dose", "code": "SD-L01", "name": "Tablet Line 01", "state": "running"},
    {"id": "line-solid-02", "areaCode": "solid_dose", "code": "SD-L02", "name": "Coating Line 02", "state": "idle"},
    {"id": "line-liquid-01", "areaCode": "liquids", "code": "LIQ-L01", "name": "Liquid Filling Line 01", "state": "running"},
    {"id": "line-sterile-01", "areaCode": "sterile_injectables", "code": "ST-L01", "name": "Aseptic Filling Line 01", "state": "maintenance"},
]
EQUIPMENT = [
    {"id": "eq-001", "lineId": "line-solid-01", "assetCode": "TAB-001", "name": "Tablet Press 01", "type": "tablet_press", "criticality": "high", "state": "running"},
    {"id": "eq-002", "lineId": "line-solid-01", "assetCode": "BLD-001", "name": "Bin Blender 01", "type": "blender", "criticality": "medium", "state": "running"},
    {"id": "eq-003", "lineId": "line-solid-02", "assetCode": "COT-002", "name": "Coating Pan 02", "type": "coater", "criticality": "high", "state": "idle"},
    {"id": "eq-004", "lineId": "line-liquid-01", "assetCode": "FIL-101", "name": "Liquid Filler 01", "type": "filler", "criticality": "critical", "state": "running"},
    {"id": "eq-005", "lineId": "line-sterile-01", "assetCode": "ASE-001", "name": "Aseptic Filling System", "type": "aseptic_filler", "criticality": "critical", "state": "maintenance"},
]
EVENTS = [
    {"id": "evt-001", "equipmentId": "eq-003", "severity": "warning", "title": "Coating line awaiting next scheduled activity", "status": "active", "raisedAt": "2026-12-14T08:20:00Z"},
    {"id": "evt-002", "equipmentId": "eq-005", "severity": "info", "title": "Planned maintenance reference", "status": "active", "raisedAt": "2026-12-14T07:00:00Z"},
]
TELEMETRY = [
    {"tagCode": "DEMO.SD.L01.STATE", "value": "running", "unit": None, "observedAt": "2026-12-14T09:59:58Z", "sourceSystem": "DEMO-HISTORIAN", "qualityCode": "good"},
    {"tagCode": "DEMO.LIQ.L01.SPEED", "value": 82.5, "unit": "units/min", "observedAt": "2026-12-14T09:59:55Z", "sourceSystem": "DEMO-HISTORIAN", "qualityCode": "good"},
    {"tagCode": "DEMO.UTIL.STEAM", "value": 1.8, "unit": "bar", "observedAt": "2026-12-14T09:59:50Z", "sourceSystem": "DEMO-HISTORIAN", "qualityCode": "good"},
]

def envelope(data, site_code: str | None = None):
    return {
        "data": data,
        "meta": {
            "requestId": str(uuid4()),
            "generatedAt": datetime.now(timezone.utc).isoformat(),
            "siteCode": site_code or SITE["code"],
            "dataMode": "synthetic",
            "isSynthetic": True,
            "demoOnly": True,
        },
    }

@app.get("/")
def root():
    return envelope({"service": "Orbita Pharma Demo API", "docs": "/api/docs"})

@app.get("/api/v1/health")
def health():
    return envelope({"status": "ok", "mode": "demo", "database": "not_configured", "identity": "not_configured"})

@app.get("/api/v1/sites")
def list_sites():
    return envelope([SITE])

@app.get("/api/v1/sites/{site_id}/overview")
def site_overview(site_id: str):
    if site_id != SITE["id"]:
        raise HTTPException(status_code=404, detail={"code": "SITE_NOT_FOUND", "message": "Site not found in demo dataset"})
    return envelope({
        "site": SITE,
        "kpis": [
            {"code": "availability", "label": "Availability", "value": 91.4, "unit": "%"},
            {"code": "active_lines", "label": "Active lines", "value": 2, "unit": "lines"},
            {"code": "open_events", "label": "Open events", "value": len(EVENTS), "unit": "events"},
            {"code": "equipment_count", "label": "Tracked equipment", "value": len(EQUIPMENT), "unit": "assets"},
        ],
    })

@app.get("/api/v1/sites/{site_id}/areas")
def list_areas(site_id: str):
    _require_demo_site(site_id)
    return envelope(AREAS)

@app.get("/api/v1/sites/{site_id}/lines")
def list_lines(site_id: str):
    _require_demo_site(site_id)
    return envelope(LINES)

@app.get("/api/v1/sites/{site_id}/equipment")
def list_equipment(site_id: str, line_id: str | None = None):
    _require_demo_site(site_id)
    items = [item for item in EQUIPMENT if line_id is None or item["lineId"] == line_id]
    return envelope(items)

@app.get("/api/v1/sites/{site_id}/events")
def list_events(site_id: str, severity: str | None = Query(default=None, pattern="^(info|warning|critical)$")):
    _require_demo_site(site_id)
    items = [item for item in EVENTS if severity is None or item["severity"] == severity]
    return envelope(items)

@app.get("/api/v1/sites/{site_id}/workflows/operations")
def operations_workflow(site_id: str):
    """Join synthetic events to equipment, line and area context for a read-only work queue."""
    _require_demo_site(site_id)
    equipment_by_id = {item["id"]: item for item in EQUIPMENT}
    lines_by_id = {item["id"]: item for item in LINES}
    areas_by_code = {item["code"]: item for item in AREAS}
    owner_by_area = {
        "solid_dose": "Production",
        "liquids": "Production",
        "sterile_injectables": "Quality and Engineering",
        "utilities": "Engineering",
    }
    next_step_by_severity = {
        "critical": "Escalate to the site-approved response procedure",
        "warning": "Review the source record and assign an accountable owner",
        "info": "Review during the next scheduled coordination",
    }
    items = []
    for event in EVENTS:
        equipment = equipment_by_id.get(event.get("equipmentId"))
        line = lines_by_id.get(equipment.get("lineId")) if equipment else None
        area = areas_by_code.get(line.get("areaCode")) if line else None
        severity = event.get("severity", "info")
        items.append({
            "event": event,
            "equipment": equipment,
            "line": line,
            "area": area,
            "recommendedTeam": owner_by_area.get(area.get("code"), "Site operations") if area else "Site operations",
            "suggestedNextStep": next_step_by_severity.get(severity, "Review event context"),
            "isSynthetic": True,
            "readOnly": True,
        })
    return envelope(items)


@app.get("/api/v1/sites/{site_id}/telemetry")
def list_telemetry(site_id: str, tag_code: str | None = None):
    _require_demo_site(site_id)
    items = [item for item in TELEMETRY if tag_code is None or item["tagCode"] == tag_code]
    return envelope(items)

def _require_demo_site(site_id: str):
    if site_id != SITE["id"]:
        raise HTTPException(status_code=404, detail={"code": "SITE_NOT_FOUND", "message": "Site not found in demo dataset"})
