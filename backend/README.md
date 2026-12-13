# Orbita Pharma Demo API

This is an executable **local demonstration API**, not a production service.

## Run locally

From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/api/docs`.

On Windows PowerShell, activate with `.venv\\Scripts\\Activate.ps1`.

## Read-only demo endpoints

- `GET /api/v1/health`
- `GET /api/v1/sites`
- `GET /api/v1/sites/{site_id}/overview`
- `GET /api/v1/sites/{site_id}/areas`
- `GET /api/v1/sites/{site_id}/lines`
- `GET /api/v1/sites/{site_id}/equipment`
- `GET /api/v1/sites/{site_id}/events`
- `GET /api/v1/sites/{site_id}/telemetry`

Demo site ID: `site-demo-001`.

Every response identifies `dataMode=synthetic`, `isSynthetic=true` and `demoOnly=true`. No write routes, database connection, OIDC authentication or plant connector is included. The service refuses to start when `DEMO_MODE=false`; do not remove this guard to expose it in production.

## Tests

```bash
cd backend
pytest -q
```

## Production gates

Production requires a separately reviewed implementation of OIDC token verification, server-side site/group permission enforcement, database migrations and least-privilege database roles, protected audit export, rate limiting, TLS termination, secrets management, security testing and Quality/CSV assessment for any intended GxP use. This demo must remain isolated from OT networks and must never issue commands to control systems.
