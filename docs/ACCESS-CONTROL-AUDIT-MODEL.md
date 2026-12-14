# ORBITA PHARMA — Access control and audit model

**Status:** implementation blueprint and database migration for review. It is not a deployed identity or authorization service.

## Authorization model

- Identity: production identities must be validated through the customer's approved OIDC provider. Never trust a browser-supplied user ID, role, site ID grant or permission list.
- Roles: named job-function bundles (for example site viewer, production supervisor, quality reviewer, maintenance planner, group analyst).
- Permissions: stable action identifiers such as `dashboard.read`, `equipment.read`, `events.read`, `reports.read` and `audit.read`.
- Role-permission mapping: `role_permissions` links roles to permission catalogue entries.
- Scope: each `user_role_assignments` record is global, site-scoped or holding-group-scoped. A single assignment cannot combine site and group scope.
- Holding groups: `holding_groups` and `holding_group_sites` map sites to a holding group. A site may belong to at most one group in this initial model.
- Enforcement: every API request checks identity, active assignment, permission and exact requested scope on the server. Group membership must never be inferred from site access.

## Database migration

Apply `database/migrations/002_scoped_rbac_audit_hardening.sql` only after:
1. Reviewing the migration against the exact target PostgreSQL version and current schema.
2. Taking and verifying a restorable backup.
3. Testing against a disposable copy with representative existing assignments.
4. Scheduling an approved change window and rollback plan.

The migration replaces the old composite assignment key with a surrogate key. This is necessary because PostgreSQL primary-key columns are implicitly NOT NULL; the previous composite key therefore could not represent a global assignment with a NULL site scope.

## Audit protection

The migration adds indexes and a trigger that rejects ordinary UPDATE and DELETE operations on `audit_events`. This is defense in depth, not tamper-proof storage: database owners and superusers can bypass or replace triggers. Production must use a separate runtime database role with SELECT/INSERT only, restricted ownership, monitored privileged access, and export to a separately administered immutable log sink.

Audit records should capture actor identity, action, entity, timestamp, reason where required, before/after state where safe, and a correlation ID. Never store passwords, tokens, secrets or unnecessary personal data in audit payloads.

## Required verification

- Global role assignment works without a site or group scope.
- Site-scoped role assignment cannot access another site.
- Group-scoped role assignment can access only sites explicitly linked to that group.
- Inactive users, roles, groups and sites are denied.
- Missing permission is denied by default.
- Revoked grants take effect within the documented session/token policy.
- Audit rows reject UPDATE and DELETE for the runtime role.
- Privileged database actions are separately monitored.
- API tests cover cross-site and cross-group denial, not only successful access.

## Not delivered by this migration

No OIDC provider, login screen, session lifecycle, server-side authorization middleware, permission seed data, runtime DB grants, production audit sink, or GxP/CSV validation is installed by this SQL. These require application implementation, customer identity integration, security review and Quality/CSV approval where applicable.
