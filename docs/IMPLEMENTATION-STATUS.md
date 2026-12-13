# Orbita Pharma — Implementation Status

**Last updated:** 14 December 2026

## Current repository state

### Demonstrator UI
- Executive overview and holding overview.
- Production domain pages for solid dose, liquids and sterile injectables.
- Plant monitoring and equipment drill-down.
- Reports and analytics.
- Environmental / HVAC demonstrator.
- Utilities / energy demonstrator.
- Presentation Center.

All displayed operational values in the demonstrator are synthetic unless a future page explicitly states otherwise. No live factory connection is established by the current repository.

### Data model artifacts
- Base PostgreSQL schema.
- Monitoring extensions.
- Holding / multi-site model.
- Environmental and utilities model.
- Security/access/audit hardening draft (migration 004).

Migrations are design artifacts. They have not been executed against a customer database. Review dependencies, migration order, SQL permissions, backup/rollback and test on a disposable development database before use.

### Engineering documentation
- International benchmark.
- Architecture and security / GxP design principles.
- API contract.
- OT read-only integration standard.
- Role/access matrix.
- Factory pilot plan.
- Demo walkthrough.

### Automated checks
A dependency-free structural validation script and GitHub Actions workflow are included. A green structural check does not establish browser compatibility, application functionality, security, database correctness or GxP validation.

## Not yet implemented / not yet evidenced

- Production backend service and API endpoints.
- OIDC integration and enforced server-side authorization.
- Database migrations executed and tested.
- OT connector, historian adapter or live plant data.
- Browser/mobile end-to-end testing.
- Security penetration testing and threat-model sign-off.
- Validated intended use, CSV package or regulatory compliance claim.
- Customer pilot, acceptance evidence or quantified ROI.

## Recommended next engineering increments

1. Establish backend runtime and automated unit/integration tests.
2. Implement identity provider integration and scope enforcement.
3. Implement read-only API for sites, assets, events and telemetry.
4. Build connector simulator and source-health monitoring.
5. Execute schema/migration tests in disposable PostgreSQL.
6. Connect sanitized sample dataset to dashboards through API.
7. Conduct customer discovery and define pilot acceptance criteria.
