"""PostgreSQL persistence for one-time OIDC login transactions.

The database stores only a SHA-256 digest of state. Nonce and PKCE verifier
are encrypted with Fernet using a key supplied by the deployment secret
manager. The caller owns transaction commit/rollback and connection scope.
"""
from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone

from cryptography.fernet import Fernet, InvalidToken

from app.security.oidc_transactions import (
    OIDCLoginTransaction,
    OIDCTransactionError,
    validate_login_transaction,
)


class OIDCTransactionStoreError(Exception):
    """Raised when transaction persistence or decryption cannot be trusted."""


def _fernet(key: str | bytes | None = None) -> Fernet:
    material = key if key is not None else os.getenv("OIDC_TRANSACTION_ENCRYPTION_KEY")
    if isinstance(material, str):
        material = material.encode("ascii")
    if not isinstance(material, bytes):
        raise OIDCTransactionStoreError("OIDC transaction encryption key is not configured")
    try:
        return Fernet(material)
    except (ValueError, TypeError) as exc:
        raise OIDCTransactionStoreError("OIDC transaction encryption key is invalid") from exc


def _state_digest(state: str) -> bytes:
    if not isinstance(state, str) or not state:
        raise OIDCTransactionStoreError("Invalid OIDC state")
    return hashlib.sha256(state.encode("utf-8")).digest()


def store_login_transaction(conn, transaction: OIDCLoginTransaction, *, encryption_key=None) -> None:
    """Persist transaction material; caller must commit before redirecting."""
    if not isinstance(transaction, OIDCLoginTransaction):
        raise OIDCTransactionStoreError("Invalid OIDC login transaction")
    try:
        validate_login_transaction(transaction, transaction.state, now=transaction.created_at)
        payload = json.dumps(
            {"nonce": transaction.nonce, "code_verifier": transaction.code_verifier},
            separators=(",", ":"),
        ).encode("utf-8")
        encrypted = _fernet(encryption_key).encrypt(payload)
        conn.execute(
            """
            INSERT INTO oidc_login_transactions
                (state_hash, encrypted_payload, created_at, expires_at)
            VALUES (%s, %s, %s, %s)
            """,
            (
                _state_digest(transaction.state),
                encrypted,
                transaction.created_at,
                transaction.expires_at,
            ),
        )
    except OIDCTransactionError as exc:
        raise OIDCTransactionStoreError("Invalid OIDC login transaction") from exc
    except OIDCTransactionStoreError:
        raise
    except Exception as exc:
        raise OIDCTransactionStoreError("Unable to persist OIDC login transaction") from exc


def consume_login_transaction(
    conn,
    returned_state: str,
    *,
    encryption_key=None,
    now: datetime | None = None,
) -> OIDCLoginTransaction:
    """Atomically delete and return one transaction matching the callback state.

    The caller must commit this DELETE before exchanging the authorization code.
    This makes concurrent/replayed callbacks unable to consume the same row
    when each request uses a correctly committed database transaction.
    """
    if not isinstance(returned_state, str) or not returned_state:
        raise OIDCTransactionStoreError("Missing OIDC callback state")
    try:
        row = conn.execute(
            """
            DELETE FROM oidc_login_transactions
            WHERE state_hash = %s
            RETURNING encrypted_payload, created_at, expires_at
            """,
            (_state_digest(returned_state),),
        ).fetchone()
        if row is None:
            raise OIDCTransactionStoreError("Unknown or already consumed OIDC transaction")

        encrypted_payload, created_at, expires_at = row
        try:
            payload = json.loads(_fernet(encryption_key).decrypt(bytes(encrypted_payload)))
            transaction = OIDCLoginTransaction(
                state=returned_state,
                nonce=payload["nonce"],
                code_verifier=payload["code_verifier"],
                created_at=created_at,
                expires_at=expires_at,
            )
        except (InvalidToken, ValueError, TypeError, KeyError) as exc:
            raise OIDCTransactionStoreError("Stored OIDC transaction cannot be decrypted") from exc

        try:
            return validate_login_transaction(
                transaction,
                returned_state,
                now=now or datetime.now(timezone.utc),
            )
        except OIDCTransactionError as exc:
            raise OIDCTransactionStoreError("OIDC transaction is invalid or expired") from exc
    except OIDCTransactionStoreError:
        raise
    except Exception as exc:
        raise OIDCTransactionStoreError("Unable to consume OIDC login transaction") from exc
