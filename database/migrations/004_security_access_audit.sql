-- ORBITA PHARMA — Migration 004
-- Authorization grants, permission catalog, audit hardening and integration metadata.
-- Draft for engineering/security review. Apply only through controlled migration tooling.
-- Assumes schema.sql and migrations 001–003 have been reviewed and applied.

CREATE TABLE app_permissions (
 permission_code TEXT PRIMARY KEY,
 description TEXT NOT NULL
);

INSERT INTO app_permissions(permission_code, description) VALUES
 ('dashboard.read','Read operational dashboards'),
 ('reports.read','Read operational reports'),
 ('equipment.read','Read equipment and asset information'),
 ('events.read','Read events and alarms'),
 ('events.acknowledge','Acknowledge application-level event references'),
 ('configuration.read','Read site configuration'),
 ('configuration.manage','Manage approved application configuration'),
 ('users.manage','Manage application users and access'),
 ('integration.read','Read integration status and mapping metadata'),
 ('audit.read','Read audit events')
ON CONFLICT(permission_code) DO NOTHING;

CREATE TABLE role_permission_grants (
 role_id UUID NOT NULL REFERENCES app_roles(id) ON DELETE CASCADE,
 permission_code TEXT NOT NULL REFERENCES app_permissions(permission_code),
 PRIMARY KEY(role_id, permission_code)
);

-- Explicit scope grants avoid relying on nullable site IDs in the legacy
-- user_role_assignments primary key. A grant is either site-scoped or group-scoped.
CREATE TABLE access_scope_grants (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 user_id UUID NOT NULL REFERENCES app_users(id),
 role_id UUID NOT NULL REFERENCES app_roles(id),
 site_id UUID REFERENCES sites(id),
 group_id UUID REFERENCES holding_groups(id),
 granted_by TEXT NOT NULL,
 granted_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 expires_at TIMESTAMPTZ,
 CHECK ((site_id IS NOT NULL)::int + (group_id IS NOT NULL)::int = 1),
 CHECK (expires_at IS NULL OR expires_at > granted_at)
);
CREATE INDEX access_scope_user_idx ON access_scope_grants(user_id, site_id, group_id);
CREATE INDEX access_scope_expiry_idx ON access_scope_grants(expires_at)
 WHERE expires_at IS NOT NULL;

CREATE TABLE integration_endpoint_metadata (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 source_id UUID NOT NULL REFERENCES integration_sources(id) ON DELETE CASCADE,
 protocol_family TEXT NOT NULL CHECK(protocol_family IN ('https_api','opc_ua_gateway','historian_api','sftp_drop','manual_import','other')),
 endpoint_reference TEXT NOT NULL,
 credential_reference TEXT,
 certificate_reference TEXT,
 approved_network_zone TEXT NOT NULL,
 approved_by TEXT,
 approved_at TIMESTAMPTZ,
 metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
 UNIQUE(source_id, endpoint_reference)
);
-- Store secret-manager references only; never store passwords, tokens or private keys here.

CREATE TABLE audit_event_reviews (
 id BIGSERIAL PRIMARY KEY,
 reviewed_from TIMESTAMPTZ NOT NULL,
 reviewed_to TIMESTAMPTZ NOT NULL,
 reviewer_identity TEXT NOT NULL,
 reviewed_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 review_outcome TEXT NOT NULL CHECK(review_outcome IN ('no_issue','issue_found','follow_up_required')),
 review_reference TEXT NOT NULL,
 CHECK(reviewed_to > reviewed_from)
);

-- Audit records are append-only for the application role. Database owners can
-- still alter objects; production deployment must separate owner/migration roles
-- from runtime roles and ship protected logs to a separately administered sink.
CREATE OR REPLACE FUNCTION prevent_audit_event_mutation()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 RAISE EXCEPTION 'audit_events is append-only; updates and deletes are prohibited';
END;
$$;

CREATE TRIGGER audit_events_no_update
 BEFORE UPDATE ON audit_events
 FOR EACH ROW EXECUTE FUNCTION prevent_audit_event_mutation();

CREATE TRIGGER audit_events_no_delete
 BEFORE DELETE ON audit_events
 FOR EACH ROW EXECUTE FUNCTION prevent_audit_event_mutation();

-- Runtime application role must receive INSERT and narrowly scoped SELECT only.
-- Do not grant UPDATE, DELETE, TRUNCATE, ownership or DDL rights to runtime roles.
-- Add site/group row-level security only after authorization functions and
-- connection-pool identity propagation are reviewed and tested for the target deployment.
