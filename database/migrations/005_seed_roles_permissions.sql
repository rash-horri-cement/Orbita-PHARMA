-- ORBITA PHARMA — Migration 005
-- Idempotent role and permission catalogue seed.
-- Requires migrations 002_scoped_rbac_audit_hardening.sql and
-- 004_security_access_audit.sql. Review role scope with each site before use.
-- These are catalogue definitions only; no users or access grants are created.

BEGIN;

INSERT INTO app_roles(role_code, role_name) VALUES
 ('group_viewer','مشاهده‌گر هلدینگ'),
 ('group_analyst','تحلیل‌گر هلدینگ'),
 ('site_operations','کاربر عملیات سایت'),
 ('engineering','مهندسی سایت'),
 ('integration_operator','اپراتور یکپارچه‌سازی'),
 ('site_administrator','مدیر سامانه سایت'),
 ('quality_reviewer','بازبین کیفیت'),
 ('platform_security_admin','مدیر امنیت سامانه')
ON CONFLICT(role_code) DO UPDATE
 SET role_name = EXCLUDED.role_name;

-- Permission assignments are deliberately explicit and conservative.
-- Scope is enforced separately by the user's site/group grant.
WITH role_permission_codes(role_code, permission_code) AS (
 VALUES
 -- Holding-level roles: read-only access; group scope does not imply site admin.
 ('group_viewer','dashboard.read'),
 ('group_viewer','reports.read'),
 ('group_viewer','equipment.read'),
 ('group_viewer','events.read'),
 ('group_viewer','quality.read'),
 ('group_viewer','maintenance.read'),
 ('group_viewer','sales.read'),
 ('group_viewer','shipping.read'),
 ('group_viewer','warehouse.read'),
 ('group_viewer','utilities.read'),
 ('group_viewer','environment.read'),

 ('group_analyst','dashboard.read'),
 ('group_analyst','reports.read'),
 ('group_analyst','equipment.read'),
 ('group_analyst','events.read'),
 ('group_analyst','quality.read'),
 ('group_analyst','maintenance.read'),
 ('group_analyst','sales.read'),
 ('group_analyst','shipping.read'),
 ('group_analyst','warehouse.read'),
 ('group_analyst','utilities.read'),
 ('group_analyst','environment.read'),

 ('site_operations','dashboard.read'),
 ('site_operations','reports.read'),
 ('site_operations','equipment.read'),
 ('site_operations','events.read'),
 ('site_operations','events.acknowledge'),
 ('site_operations','quality.read'),
 ('site_operations','maintenance.read'),
 ('site_operations','sales.read'),
 ('site_operations','shipping.read'),
 ('site_operations','warehouse.read'),
 ('site_operations','utilities.read'),
 ('site_operations','environment.read'),

 ('engineering','dashboard.read'),
 ('engineering','reports.read'),
 ('engineering','equipment.read'),
 ('engineering','events.read'),
 ('engineering','maintenance.read'),
 ('engineering','utilities.read'),
 ('engineering','environment.read'),
 ('engineering','configuration.read'),
 ('engineering','integration.read'),

 ('integration_operator','dashboard.read'),
 ('integration_operator','equipment.read'),
 ('integration_operator','events.read'),
 ('integration_operator','integration.read'),

 ('site_administrator','dashboard.read'),
 ('site_administrator','reports.read'),
 ('site_administrator','equipment.read'),
 ('site_administrator','events.read'),
 ('site_administrator','quality.read'),
 ('site_administrator','maintenance.read'),
 ('site_administrator','sales.read'),
 ('site_administrator','shipping.read'),
 ('site_administrator','warehouse.read'),
 ('site_administrator','utilities.read'),
 ('site_administrator','environment.read'),
 ('site_administrator','configuration.read'),
 ('site_administrator','configuration.manage'),
 ('site_administrator','users.manage'),
 ('site_administrator','audit.read'),

 ('quality_reviewer','dashboard.read'),
 ('quality_reviewer','reports.read'),
 ('quality_reviewer','quality.read'),
 ('quality_reviewer','events.read'),
 ('quality_reviewer','audit.read'),

 ('platform_security_admin','users.manage'),
 ('platform_security_admin','configuration.read'),
 ('platform_security_admin','integration.read'),
 ('platform_security_admin','audit.read')
)
INSERT INTO role_permissions(role_id, permission_id)
SELECT r.id, p.id
FROM role_permission_codes rpc
JOIN app_roles r ON r.role_code = rpc.role_code
JOIN app_permissions p ON p.permission_code = rpc.permission_code
ON CONFLICT(role_id, permission_id) DO NOTHING;

COMMIT;

-- Important:
-- * This seed creates no users, passwords, sessions or access grants.
-- * A role is inert until assigned an explicit global/site/group scope.
-- * Enforce scopes and permissions on the server for every request.
-- * Quality review permission is not product release or GMP disposition.
-- * Platform security administration does not confer quality approval rights.
