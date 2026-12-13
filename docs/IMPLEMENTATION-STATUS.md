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
- API tests and a dedicated GitHub Actions backend test workflow.

All operational values remain synthetic. The API explicitly labels every response as synthetic and demo-only.

## Data model artifacts
- Base PostgreSQL schema and migrations 001–004.
- Migration files are design artifacts and have not been executed against PostgreSQL. Dependency review, migration-order testing, rollback testing and database security review remain open.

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
1. Add PostgreSQL-backed repository layer and disposable-database migration tests.
2. Implement OIDC using the customer's approved identity provider and enforce site/group grants.
3. Add a connector simulator that emits explicitly synthetic, quality-tagged observations.
4. Connect selected dashboard cards to the API.
5. Run browser-level tests and complete the factory security / Quality discovery gates.
