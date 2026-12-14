-- ORBITA PHARMA: scoped RBAC and audit hardening migration
-- Apply only after reviewing against the target database and taking a verified backup.
-- This migration changes authorization metadata only; it does not grant application access.

BEGIN;

CREATE TABLE IF NOT EXISTS app_permissions (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 permission_code TEXT NOT NULL UNIQUE,
 description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS role_permissions (
 role_id UUID NOT NULL REFERENCES app_roles(id) ON DELETE RESTRICT,
 permission_id UUID NOT NULL REFERENCES app_permissions(id) ON DELETE RESTRICT,
 PRIMARY KEY(role_id, permission_id)
);

CREATE TABLE IF NOT EXISTS holding_groups (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 group_code TEXT NOT NULL UNIQUE,
 group_name TEXT NOT NULL,
 active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS holding_group_sites (
 group_id UUID NOT NULL REFERENCES holding_groups(id) ON DELETE RESTRICT,
 site_id UUID NOT NULL UNIQUE REFERENCES sites(id) ON DELETE RESTRICT,
 PRIMARY KEY(group_id, site_id)
);

-- Replace the old composite key. PostgreSQL leaves the former PK columns NOT
-- NULL after dropping the key, so site_id must explicitly become nullable to
-- represent approved global and holding-group grants.
ALTER TABLE user_role_assignments
 ADD COLUMN IF NOT EXISTS id UUID DEFAULT gen_random_uuid();
UPDATE user_role_assignments SET id = gen_random_uuid() WHERE id IS NULL;
ALTER TABLE user_role_assignments ALTER COLUMN id SET NOT NULL;
ALTER TABLE user_role_assignments
 DROP CONSTRAINT IF EXISTS user_role_assignments_pkey;
ALTER TABLE user_role_assignments
 ADD CONSTRAINT user_role_assignments_pkey PRIMARY KEY(id);
ALTER TABLE user_role_assignments ALTER COLUMN site_id DROP NOT NULL;
ALTER TABLE user_role_assignments
 ADD COLUMN IF NOT EXISTS group_id UUID REFERENCES holding_groups(id) ON DELETE RESTRICT;
ALTER TABLE user_role_assignments
 ADD COLUMN IF NOT EXISTS created_at TIMESTAMPTZ NOT NULL DEFAULT now();
ALTER TABLE user_role_assignments
 DROP CONSTRAINT IF EXISTS user_role_assignments_one_scope;
ALTER TABLE user_role_assignments
 ADD CONSTRAINT user_role_assignments_one_scope
 CHECK (NOT (site_id IS NOT NULL AND group_id IS NOT NULL));

CREATE UNIQUE INDEX IF NOT EXISTS user_role_global_unique
 ON user_role_assignments(user_id, role_id)
 WHERE site_id IS NULL AND group_id IS NULL;
CREATE UNIQUE INDEX IF NOT EXISTS user_role_site_unique
 ON user_role_assignments(user_id, role_id, site_id)
 WHERE site_id IS NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS user_role_group_unique
 ON user_role_assignments(user_id, role_id, group_id)
 WHERE group_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS user_role_assignments_user_idx
 ON user_role_assignments(user_id);
CREATE INDEX IF NOT EXISTS role_permissions_permission_idx
 ON role_permissions(permission_id);

CREATE INDEX IF NOT EXISTS audit_events_occurred_idx
 ON audit_events(occurred_at DESC);
CREATE INDEX IF NOT EXISTS audit_events_entity_idx
 ON audit_events(entity_type, entity_id, occurred_at DESC);
CREATE INDEX IF NOT EXISTS audit_events_actor_idx
 ON audit_events(actor_identity, occurred_at DESC);

CREATE OR REPLACE FUNCTION prevent_audit_event_mutation()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 RAISE EXCEPTION 'audit_events is append-only';
END;
$$;

DROP TRIGGER IF EXISTS audit_events_append_only ON audit_events;
CREATE TRIGGER audit_events_append_only
 BEFORE UPDATE OR DELETE ON audit_events
 FOR EACH ROW EXECUTE FUNCTION prevent_audit_event_mutation();

COMMIT;

-- Deployment gate (must be completed by the database administrator):
-- 1) Grant the runtime role SELECT/INSERT on audit_events, never UPDATE/DELETE.
-- 2) Grant schema/table privileges explicitly; do not use a superuser runtime.
-- 3) Implement server-side OIDC validation and permission + site/group checks.
-- 4) Test global, site-scoped and group-scoped access, including cross-site denial.
-- 5) Protect audit exports in a separately administered immutable log sink.
-- This migration alone does not provide authentication or production authorization.
