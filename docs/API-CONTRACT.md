# Orbita Pharma — API Contract (v0.1)

**Status:** Design contract for implementation. No production API is currently claimed to exist.

## Principles
- All endpoints are HTTPS in the customer-approved application zone.
- Authentication is delegated to the customer's approved OIDC/identity provider in production.
- Authorization is enforced server-side for every request and every site/group scope.
- API responses include source and data-quality metadata where applicable.
- No endpoint writes to PLC, DCS, SCADA, BMS or EMS control points.
- The API is not a validated MES/QMS/EMS interface by virtue of this document.

## Common response envelope

```json
{
  "data": [],
  "meta": {
    "requestId": "server-generated-correlation-id",
    "generatedAt": "2026-01-01T10:00:00Z",
    "siteCode": "SITE-DEMO",
    "dataMode": "synthetic"
  }
}
```

For errors, return a stable error code, safe message and request ID. Never return credentials, stack traces, SQL, internal hostnames or secret-manager values.

## Endpoint catalogue

| Method | Path | Purpose | Required permission |
|---|---|---|---|
| GET | /api/v1/health | Application liveness/readiness | Authenticated health role or platform probe |
| GET | /api/v1/sites | Sites visible to caller | dashboard.read |
| GET | /api/v1/sites/{siteId}/overview | Executive KPI snapshot | dashboard.read |
| GET | /api/v1/sites/{siteId}/areas | Production area register | dashboard.read |
| GET | /api/v1/sites/{siteId}/lines | Line status and source freshness | dashboard.read |
| GET | /api/v1/sites/{siteId}/equipment | Equipment register | equipment.read |
| GET | /api/v1/sites/{siteId}/events | Operational event references | events.read |\n| GET | /api/v1/sites/{siteId}/workflows/operations | Read-only event-to-equipment-to-area work queue | events.read + equipment.read |
| GET | /api/v1/sites/{siteId}/telemetry | Approved read-only observations | equipment.read |
| GET | /api/v1/sites/{siteId}/environment/zones | Environmental zone register | dashboard.read |
| GET | /api/v1/sites/{siteId}/utilities/meters | Utility meter register | dashboard.read |
| GET | /api/v1/sites/{siteId}/integrations/health | Connector and source health | integration.read |
| GET | /api/v1/sites/{siteId}/reports | Available report definitions | reports.read |
| GET | /api/v1/audit-events | Authorized audit search | audit.read |

### Operations workflow aggregation

`GET /api/v1/sites/{siteId}/workflows/operations` joins each event reference to its equipment, production line and area when those relationships are available. It returns a suggested responsible team and a suggested review step to support cross-functional triage. These are routing hints only: they do not assign a real employee, create a CMMS work order, acknowledge an alarm, close an event or authorize a production decision. The demo implementation returns synthetic, read-only records.

No general-purpose write endpoint is defined for telemetry, source alarms, environmental measurements or equipment states. Any future application configuration endpoint requires a separate threat model, role design, validation and change-control review.

## Query conventions

- Time windows use ISO 8601 UTC timestamps: `from`, `to`.
- Pagination uses opaque `cursor` and bounded `limit` (default 50, maximum 500).
- Filter values are allowlisted; SQL must use parameterized queries.
- Every site-scoped request checks that the authenticated identity has an active grant for that exact site.
- Holding-level requests require a separate group grant; site membership is not implicitly elevated to group access.
- Responses identify `observedAt`, `ingestedAt`, `sourceSystem`, `qualityCode` and `isSynthetic` where the data model supports them.

## Example telemetry item

```json
{
  "tagCode": "DEMO.LINE01.STATE",
  "value": "running",
  "unit": null,
  "observedAt": "2026-01-01T09:59:58Z",
  "ingestedAt": "2026-01-01T10:00:00Z",
  "sourceSystem": "DEMO-HISTORIAN",
  "qualityCode": "good",
  "isSynthetic": true
}
```

## Security requirements

1. Validate issuer, audience, signature, expiry and nonce/state through a maintained OIDC library.
2. Enforce least privilege and site/group scope on the server for every query.
3. Apply rate limits, request size limits, input validation and safe error handling.
4. Use TLS, managed secrets, key rotation and security event logging.
5. Protect audit events from runtime update/delete privileges and export protected copies to a separately administered log sink.
6. Do not expose source endpoints, credentials or OT network topology to browser clients.
7. Do not accept client-supplied role, site authorization or synthetic/real provenance as trusted claims.
8. Test cross-site access denial, expired identity, revoked grant and source outage behavior.

## Operational readiness gates

Before deployment: threat model, API security testing, access-control tests, backup/restore test, monitoring/alerting, vulnerability review, privacy/data classification, retention policy and customer acceptance. If GxP intended use is proposed, Quality/CSV defines the validation scope and evidence.
