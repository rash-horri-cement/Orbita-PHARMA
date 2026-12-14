-- ORBITA PHARMA — Migration 007
-- Opaque server-side application sessions. Never store the bearer token itself.

BEGIN;

CREATE TABLE IF NOT EXISTS app_sessions (
 session_hash BYTEA PRIMARY KEY,
 user_id UUID NOT NULL REFERENCES app_users(id) ON DELETE CASCADE,
 created_at TIMESTAMPTZ NOT NULL,
 expires_at TIMESTAMPTZ NOT NULL,
 last_seen_at TIMESTAMPTZ,
 revoked_at TIMESTAMPTZ,
 CHECK (octet_length(session_hash) = 32),
 CHECK (expires_at > created_at),
 CHECK (expires_at <= created_at + INTERVAL '12 hours'),
 CHECK (last_seen_at IS NULL OR last_seen_at >= created_at),
 CHECK (revoked_at IS NULL OR revoked_at >= created_at)
);

CREATE INDEX IF NOT EXISTS app_sessions_user_active_idx
 ON app_sessions(user_id, expires_at) WHERE revoked_at IS NULL;
CREATE INDEX IF NOT EXISTS app_sessions_expiry_idx ON app_sessions(expires_at);

COMMENT ON TABLE app_sessions IS
 'Opaque server-side sessions. Only SHA-256 token digests are stored; bearer tokens are returned once to the application for secure cookie delivery.';

COMMIT;

-- Runtime role: SELECT/INSERT/UPDATE/DELETE only as required on app_sessions.
-- Prefer column-level UPDATE permission limited to last_seen_at and revoked_at.
-- Never grant ownership, TRUNCATE, DDL, or access to session bearer tokens (not stored).
-- Configure cookies as Secure, HttpOnly, SameSite=Lax (or stricter), Path=/;
-- omit Domain unless a reviewed cross-subdomain design requires it.
