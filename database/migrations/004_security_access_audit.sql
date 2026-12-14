-- ORBITA PHARMA — Migration 004
-- Security metadata aligned with the canonical RBAC structures introduced in
-- 002_scoped_rbac_audit_hardening.sql. Draft: review and test before production.
-- Required order: schema.sql, 001, both 002 migrations, 003, then this file.

BEGIN;

-- Keep one permission catalogue shape: UUID primary key + unique permission code.
CREATE TABLE IF NOT EXISTS app_permissions (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 permission_code TEXT NOT NULL UNIQUE,
 description TEXT NOT NULL
);

-- Use the canonical role_permissions relation from migration 002.
CREATE TABLE IF NOT EXISTS role_permissions (
 role_id UUID NOT NULL REFERENCES app_roles(id) ON DELETE RESTRICT,
 permission_id UUID NOT NULL REFERENCES app_permissions(id) ON DELETE RESTRICT,
 PRIMARY KEY(role_id, permission_id)
);

INSERT INTO app_permissions(permission_code, description) VALUES
 ('dashboard.read','Read operational dashboards'),
 ('reports.read','Read operational reports'),
 ('equipment.read','Read equipment and asset information'),
 ('events.read','Read application event references'),
 ('events.acknowledge','Acknowledge application-level event references only'),
 ('quality.read','Read quality reference information; no batch disposition'),
 ('maintenance.read','Read maintenance records and work references'),
 ('sales.read','Read sales information'),
 ('shipping.read','Read shipment and distribution references'),
 ('warehouse.read','Read warehouse and material references'),
 ('utilities.read','Read utility and energy information'),
 ('environment.read','Read environmental and HVAC references'),
 ('configuration.read','Read approved application configuration'),
 ('configuration.manage','Manage approved application configuration'),
 ('users.manage','Manage application identities and access grants'),
 ('integration.read','Read integration status and mapping metadata'),
 ('audit.read','Read protected audit records')
ON CONFLICT(permission_code) DO UPDATE
 SET description = EXCLUDED.description;

-- Extend the canonical user_role_assignments table instead of introducing a
-- second, competing access-grant table.
ALTER TABLE app_roles
 ADD COLUMN IF NOT EXISTS active BOOLEAN NOT NULL DEFAULT TRUE;

ALTER TABLE user_role_assignments
 ADD COLUMN IF NOT EXISTS active BOOLEAN NOT NULL DEFAULT TRUE;
ALTER TABLE user_role_assignments
 ADD COLUMN IF NOT EXISTS granted_by TEXT,
 ADD COLUMN IF NOT EXISTS granted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 ADD COLUMN IF NOT EXISTS expires_at TIMESTAMPTZ;

CREATE INDEX IF NOT EXISTS user_role_assignments_expiry_idx
 ON user_role_assignments(expires_at) WHERE expires_at IS NOT NULL;

CREATE TABLE IF NOT EXISTS integration_endpoint_metadata (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 source_id UUID NOT NULL REFERENCES integration_sources(id) ON DELETE CASCADE,
 protocol_family TEXT NOT NULL CHECK(protocol_family IN
  ('https_api','opc_ua_gateway','historian_api','sftp_drop','manual_import','other')),
 endpoint_reference TEXT NOT NULL,
 credential_reference TEXT,
 certificate_reference TEXT,
 approved_network_zone TEXT NOT NULL,
 approved_by TEXT,
 approved_at TIMESTAMPTZ,
 metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
 UNIQUE(source_id, endpoint_reference)
);
-- Store secret-manager references only; never store passwords, tokens or keys.

CREATE TABLE IF NOT EXISTS audit_event_reviews (
 id BIGSERIAL PRIMARY KEY,
 reviewed_from TIMESTAMPTZ NOT NULL,
 reviewed_to TIMESTAMPTZ NOT NULL,
 reviewer_identity TEXT NOT NULL,
 reviewed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 review_outcome TEXT NOT NULL CHECK(review_outcome IN
  ('no_issue','issue_found','follow_up_required')),
 review_reference TEXT NOT NULL,
 CHECK(reviewed_to > reviewed_from)
);

-- Normalize to one append-only trigger. This protects against ordinary
-- application writes; database owners/superusers can still bypass it.
CREATE OR REPLACE FUNCTION prevent_audit_event_mutation()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 RAISE EXCEPTION 'audit_events is append-only; updates and deletes are prohibited';
END;
$$;

DROP TRIGGER IF EXISTS audit_events_append_only ON audit_events;
DROP TRIGGER IF EXISTS audit_events_no_update ON audit_events;
DROP TRIGGER IF EXISTS audit_events_no_delete ON audit_events;
CREATE TRIGGER audit_events_append_only
 BEFORE UPDATE OR DELETE ON audit_events
 FOR EACH ROW EXECUTE FUNCTION prevent_audit_event_mutation();

COMMIT;

-- Deployment gate:
-- 1) Runtime role: SELECT/INSERT only as required; never UPDATE/DELETE/TRUNCATE,
--    ownership or DDL rights on audit_events.
-- 2) Implement OIDC validation and server-side site/group permission checks.
-- 3) Test default-deny, expiry, revocation and cross-site/group isolation.
-- 4) Export audit events to a separately administered immutable log sink.
-- This migration does not provide authentication or production authorization.
