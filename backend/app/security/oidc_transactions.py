"""Provider-neutral OIDC authorization-code + PKCE transaction primitives.

This module only creates and validates transaction material. A production
integration must store transactions server-side, consume them atomically once,
exchange codes over TLS, and bind the resulting session to secure cookies.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import secrets
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


class OIDCTransactionError(Exception):
    """Raised when an OIDC login transaction is invalid or expired."""


@dataclass(frozen=True)
class OIDCLoginTransaction:
    state: str
    nonce: str
    code_verifier: str
    created_at: datetime
    expires_at: datetime

    @property
    def code_challenge(self) -> str:
        digest = hashlib.sha256(self.code_verifier.encode("ascii")).digest()
        return base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")


def create_login_transaction(
    *,
    now: datetime | None = None,
    ttl: timedelta = timedelta(minutes=10),
) -> OIDCLoginTransaction:
    """Create high-entropy OIDC state, nonce and PKCE S256 verifier."""
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None or current.utcoffset() is None:
        raise OIDCTransactionError("Transaction clock must be timezone-aware")
    if not isinstance(ttl, timedelta) or ttl <= timedelta(0) or ttl > timedelta(minutes=10):
        raise OIDCTransactionError("Transaction TTL must be positive and at most 10 minutes")

    # token_urlsafe(32) yields 43+ URL-safe characters; valid PKCE verifier.
    return OIDCLoginTransaction(
        state=secrets.token_urlsafe(32),
        nonce=secrets.token_urlsafe(32),
        code_verifier=secrets.token_urlsafe(48),
        created_at=current,
        expires_at=current + ttl,
    )


def validate_login_transaction(
    transaction: OIDCLoginTransaction | None,
    returned_state: str,
    *,
    now: datetime | None = None,
) -> OIDCLoginTransaction:
    """Validate state and expiry; caller must atomically consume stored state."""
    if not isinstance(transaction, OIDCLoginTransaction):
        raise OIDCTransactionError("Unknown login transaction")
    if not isinstance(returned_state, str) or not returned_state:
        raise OIDCTransactionError("Missing OIDC state")
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None or current.utcoffset() is None:
        raise OIDCTransactionError("Transaction clock must be timezone-aware")
    if transaction.created_at.tzinfo is None or transaction.created_at.utcoffset() is None:
        raise OIDCTransactionError("Invalid transaction creation time")
    if transaction.expires_at.tzinfo is None or transaction.expires_at.utcoffset() is None:
        raise OIDCTransactionError("Invalid transaction expiry")
    if transaction.expires_at <= transaction.created_at or current < transaction.created_at:
        raise OIDCTransactionError("Invalid transaction time window")
    if current >= transaction.expires_at:
        raise OIDCTransactionError("Login transaction expired")
    if not isinstance(transaction.state, str) or not hmac.compare_digest(transaction.state, returned_state):
        raise OIDCTransactionError("OIDC state mismatch")
    if not isinstance(transaction.nonce, str) or not transaction.nonce:
        raise OIDCTransactionError("Invalid OIDC nonce")
    if (
        not isinstance(transaction.code_verifier, str)
        or not 43 <= len(transaction.code_verifier) <= 128
        or re.fullmatch(r"[A-Za-z0-9._~-]+", transaction.code_verifier) is None
    ):
        raise OIDCTransactionError("Invalid PKCE verifier")
    return transaction
