# ORBITA PHARMA
**Integrated Pharmaceutical Intelligence & Monitoring Platform**

A multi-site operations visibility platform for solid-dose, liquid, and sterile injectable manufacturing.

> **Prototype status:** synthetic demo data only. This repository is not connected to a production system and is not validated for GxP use.

## Scope
- Executive overview across sites and manufacturing areas
- Solid-dose, liquid, and sterile injectable line monitoring
- Equipment state, downtime, alarms, utility and environmental trends
- Batch and quality-event references (read-only overview)
- Role-aware views and auditability foundations
- Approved industrial integration boundary for SCADA/Historian sources

## Architecture principles
1. Keep PLC/SCADA control functions separate from this application.
2. Default to read-only data acquisition through an approved industrial gateway.
3. Use a historian/time-series store for high-frequency telemetry.
4. Use PostgreSQL for application entities, configuration, events and reporting metadata.
5. Label all synthetic values clearly; never present them as plant facts.
6. GxP suitability requires defined intended use, risk assessment, validation and site Quality approval.

## Repository layout
- `frontend/` — browser prototype
- `database/` — PostgreSQL schema
- `docs/` — architecture, security and integration notes
- `sample-data/` — synthetic demo fixtures

## Run
Open `frontend/index.html` in a modern browser. No backend or plant connection is required for the initial demo.

## Planned integration
PLC / DCS / SCADA → site-approved read-only gateway (e.g. OPC UA where supported) → historian / integration service → application API → dashboard.

No direct browser-to-PLC connection. Orbita is not a replacement for validated MES, QMS, LIMS, EMS, BMS, SCADA or ERP, and does not make product-release decisions.

## Disclaimer
Concept demonstration only. No equipment control, batch release, quality approval or claim of GMP / 21 CFR Part 11 compliance.


## Current prototype modules
- Executive overview: `frontend/index.html`
- Plant monitoring center and clickable equipment detail: `frontend/areas/plant-monitor.html`
- Solid dose, liquids and sterile injectable area pages: `frontend/areas/`
- Reports and analytics: `frontend/areas/reports-analytics.html`
- PostgreSQL starter schema and monitoring migration: `database/`
- SCADA tag mapping and KPI/data dictionary: `docs/`

All dashboards use synthetic demonstration values. The prototype is not connected to a live plant, is not a validated GxP system, and must not be used for batch release, product quality decisions or equipment control.


## Holding / multi-site module
- Holding portfolio overview: `frontend/areas/holding-overview.html`
- Holding group and site membership migration: `database/migrations/002_holding_multisite.sql`

The portfolio page contains illustrative sample sites only. Group/site authorization must be implemented and tested server-side before real multi-tenant deployment.

## Expanded modules and presentation
- Environment & HVAC: frontend/areas/environment-hvac.html
- Utilities & Energy: frontend/areas/utilities-energy.html
- Presentation Center / pilot proposal: frontend/areas/presentation.html
- International design benchmark: docs/INTERNATIONAL-BENCHMARK.md
- Environmental and utility data model: database/migrations/003_environment_utilities.sql

These modules are demonstrator screens with synthetic values. The new migration is a design artifact and has not been executed or validated against a production database.

## Factory-facing pilot package
- Factory discovery and pilot plan: docs/FACTORY-PILOT-PLAN.md
- Live-demo walkthrough and pre-meeting checklist: docs/DEMO-WALKTHROUGH.md

The pilot plan defines scope, roles, data prerequisites, security boundaries, acceptance criteria and commercial-estimation inputs. It is a proposal template, not an agreed customer schedule or price.

## Security and integration engineering package
- API design contract: docs/API-CONTRACT.md
- OT read-only integration standard: docs/OT-READONLY-INTEGRATION.md
- Proposed role/access matrix: docs/ROLE-ACCESS-MATRIX.md
- Security/access/audit migration draft: database/migrations/004_security_access_audit.sql
- Implementation status and remaining gates: docs/IMPLEMENTATION-STATUS.md
- Dependency-free structural validation: scripts/validate_project.py
- GitHub Actions validation workflow: .github/workflows/validate.yml

The API and integration documents are contracts for future implementation; they do not mean a running backend, identity provider, connector or production security control is currently deployed.


## Executable local demo API
- FastAPI service: `backend/app/main.py`
- Setup and endpoints: `backend/README.md`
- Automated API tests: `backend/tests/test_api.py`
- CI workflow: `.github/workflows/backend-tests.yml`

Run locally from the repository root with `uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000` after installing `backend/requirements.txt`. The API is read-only, demo-only and uses synthetic fixtures. It refuses to start with `DEMO_MODE=false`. It has no production authentication, database integration or plant connection.


### Open the API-connected demo console

1. Start the API from the repository root:
   `pip install -r backend/requirements.txt`
   `uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000`
2. In a second terminal, serve the frontend:
   `python -m http.server 5500 --directory frontend --bind 127.0.0.1`
3. Open `http://127.0.0.1:5500/api-console.html` and select **Connect / Refresh**.

The console reads the demo API and displays site, line, equipment, event and telemetry records. The API CORS allowlist includes only the local frontend origins on port 5500 by default. Keep both services bound to loopback for the demo.
