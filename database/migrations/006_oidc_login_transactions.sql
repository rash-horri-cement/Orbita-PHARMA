-- ORBITA PHARMA — Migration 006
-- Server-side OIDC login transaction store.
-- State is stored only as SHA-256 digest; nonce and PKCE verifier are encrypted
-- by the application before persistence. Encryption key belongs in a secret manager.

BEGIN;

CREATE TABLE IF NOT EXISTS oidc_login_transactions (
 state_hash BYTEA PRIMARY KEY,
 encrypted_payload BYTEA NOT NULL,
 created_at TIMESTAMPTZ NOT NULL,
 expires_at TIMESTAMPTZ NOT NULL,
 CHECK (octet_length(state_hash) = 32),
 CHECK (expires_at > created_at),
 CHECK (expires_at <= created_at + INTERVAL '10 minutes')
);

CREATE INDEX IF NOT EXISTS oidc_login_transactions_expiry_idx
 ON oidc_login_transactions(expires_at);

COMMENT ON TABLE oidc_login_transactions IS
 'Short-lived one-time OIDC login transactions. State is hashed; nonce and PKCE verifier are encrypted by the application.';

COMMIT;

-- Runtime DB role: SELECT/INSERT/DELETE only on this table; no UPDATE, TRUNCATE,
-- ownership or DDL rights. Expired-row cleanup may DELETE only expired rows.
-- Configure OIDC_TRANSACTION_ENCRYPTION_KEY as a Fernet key from a secret manager.
-- Rotating the key requires draining/expiring all outstanding login transactions.
