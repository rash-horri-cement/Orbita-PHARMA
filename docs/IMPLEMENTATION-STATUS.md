# Orbita Pharma — Implementation Status

**Last updated:** 14 December 2026

## Implemented demonstrator
- Executive overview and holding overview.
- Production domain pages for solid dose, liquids and sterile injectables.
- Plant monitoring and equipment drill-down.
- Reports and analytics.
- Environmental / HVAC and utilities / energy demonstrators.
- Presentation Center.
- Local FastAPI demo service with read-only site, area, line, equipment, event and telemetry endpoints.
- API tests and GitHub Actions backend test workflow.
- Automated PostgreSQL schema/migration smoke test covering the base schema and migrations 001–004.
- Database test verifies required tables, permission seed data and append-only audit trigger behavior.

All operational values remain synthetic. The API explicitly labels every response as synthetic and demo-only.

## Data model artifacts
- Base PostgreSQL schema and migrations 001–004.
- CI applies these scripts in order to a disposable PostgreSQL 16 service. This is a migration smoke test, not production migration approval.
- Migration files remain design artifacts until reviewed, versioned migration tooling, rollback strategy, backup/restore, performance and database security reviews are completed for the target site.

## Not yet implemented / not yet evidenced
- Production backend and database integration.
- OIDC identity verification and server-side site/group authorization.
- Live OT/historian connector.
- Browser/mobile end-to-end testing.
- Security penetration testing and threat-model sign-off.
- Validated intended use, CSV package or regulatory compliance claim.
- Customer pilot and acceptance evidence.

## Demo API
See `backend/README.md`. Start only on loopback (`127.0.0.1`). The API is read-only and refuses non-demo mode. It is not to be connected to production or OT networks.

## Next engineering increments
1. Add a PostgreSQL-backed repository layer only after migration smoke tests and database access patterns are reviewed.
2. Implement OIDC using the customer's approved identity provider and enforce site/group grants.
3. Add a connector simulator that emits explicitly synthetic, quality-tagged observations.
4. Connect selected dashboard cards to the API.
5. Run browser-level tests and complete the factory security / Quality discovery gates.
