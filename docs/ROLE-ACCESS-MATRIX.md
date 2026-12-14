# Role and Access Model

This is the proposed application authorization catalogue. The factory must approve role names, scope and separation of duties before production implementation.

## Role catalogue

| Role code | Persian name | Intended scope | Permission summary |
|---|---|---|---|
| `group_viewer` | مشاهده‌گر هلدینگ | Explicit holding group | Read dashboard, reports and operational references |
| `group_analyst` | تحلیل‌گر هلدینگ | Explicit holding group | Same read scope as viewer; analysis is performed in reporting views |
| `site_operations` | کاربر عملیات سایت | Explicit site(s) | Operational reads and application-level event acknowledgement |
| `engineering` | مهندسی سایت | Explicit site(s) | Equipment, maintenance, utilities, environment, configuration-read and integration metadata |
| `integration_operator` | اپراتور یکپارچه‌سازی | Explicit source/site | Integration metadata and limited equipment/event references |
| `site_administrator` | مدیر سامانه سایت | Explicit site(s) | Approved app configuration and site-scoped user/access administration |
| `quality_reviewer` | بازبین کیفیت | Explicit site(s) | Quality references, reports and permitted audit review |
| `platform_security_admin` | مدیر امنیت سامانه | Platform security scope | Identity/access administration, integration metadata and security audit; no quality disposition |

Migration `005_seed_roles_permissions.sql` inserts these role codes and their explicit permission mappings. It creates no users, credentials, sessions or access grants. A role is inert until assigned a scope.

## Permission catalogue

The seeded permission codes are:

- Read: `dashboard.read`, `reports.read`, `equipment.read`, `events.read`, `quality.read`, `maintenance.read`, `sales.read`, `shipping.read`, `warehouse.read`, `utilities.read`, `environment.read`, `configuration.read`, `integration.read`, `audit.read`.
- Controlled application actions: `events.acknowledge`, `configuration.manage`, `users.manage`.

`events.acknowledge` means acknowledging an application-level event reference only. It must never send a command to PLC, SCADA, BMS, MES or another OT system. `quality.read` is not batch disposition, release or GMP approval.

## Scope and enforcement rules

- Deny by default. Every request must be authenticated and authorized on the server.
- Global, site and holding-group scope are distinct. A group grant does not imply unrestricted site administration.
- Site roles do not imply holding-wide access.
- Every server-side query must apply the authenticated principal's permitted site/group scope; hiding a menu item is not authorization.
- Privileged grants need a named grantor, reason, timestamp and optional expiry. Revocation must take effect promptly and be audited.
- Shared accounts are prohibited for named user activity. Service identities are separate and non-interactive.
- Emergency access requires a documented, time-limited break-glass process and retrospective review.

The canonical grant table is `user_role_assignments`, with `site_id` or `group_id` scope (or neither for a separately approved global grant). `group_user_assignments` from the earlier holding-model draft is a legacy structure, not an authorization source for new application code. Before production, inventory any rows in that table, approve a controlled data migration into the canonical grants table, verify row counts and scope, then retire the legacy structure in a separately reviewed migration.

## Separation of duties

The person who configures a sensitive operational threshold must not be the sole approver of that threshold. Quality-owned limits and classifications remain under the site's approved governance. Platform administrators cannot approve product disposition or quality release.

## Production implementation gates

The SQL migrations are schema/catalogue drafts, not an authentication system. Production requires OIDC identity validation, server-side permission and scope enforcement, connection-pool identity propagation, runtime DB grants, audit export to a separately administered immutable sink, expiry/revocation tests, cross-site isolation tests, backup/restore verification and site Quality/IT/OT approval.
