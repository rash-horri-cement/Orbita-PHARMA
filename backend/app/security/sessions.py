"""Opaque server-side session primitives; cookie delivery is handled by the web layer."""
from __future__ import annotations

import hashlib
import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


class SessionStoreError(Exception):
    """Raised when a session cannot be safely created, resolved or revoked."""


@dataclass(frozen=True)
class CreatedSession:
    token: str
    user_id: str
    created_at: datetime
    expires_at: datetime


@dataclass(frozen=True)
class ResolvedSession:
    user_id: str
    created_at: datetime
    expires_at: datetime


def _digest(token: str) -> bytes:
    if not isinstance(token, str) or not 40 <= len(token) <= 128:
        raise SessionStoreError("Invalid session token")
    try:
        token.encode("ascii")
    except UnicodeEncodeError as exc:
        raise SessionStoreError("Invalid session token") from exc
    return hashlib.sha256(token.encode("ascii")).digest()


def create_session(
    conn,
    user_id: str,
    *,
    now: datetime | None = None,
    ttl: timedelta = timedelta(hours=8),
) -> CreatedSession:
    """Create a high-entropy opaque token and persist only its SHA-256 digest."""
    if not isinstance(user_id, str) or not user_id.strip():
        raise SessionStoreError("Invalid local user identifier")
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None or current.utcoffset() is None:
        raise SessionStoreError("Session clock must be timezone-aware")
    if not isinstance(ttl, timedelta) or ttl <= timedelta(0) or ttl > timedelta(hours=12):
        raise SessionStoreError("Session TTL must be positive and at most 12 hours")

    token = secrets.token_urlsafe(48)
    expires_at = current + ttl
    try:
        cursor = conn.execute(
            """
            INSERT INTO app_sessions (session_hash, user_id, created_at, expires_at)
            SELECT %s, id, %s, %s
            FROM app_users
            WHERE id = %s AND active = TRUE
            """,
            (_digest(token), current, expires_at, user_id),
        )
        if getattr(cursor, "rowcount", 0) != 1:
            raise SessionStoreError("Local user is missing or inactive")
    except SessionStoreError:
        raise
    except Exception as exc:
        raise SessionStoreError("Unable to create application session") from exc
    return CreatedSession(token, user_id, current, expires_at)


def resolve_session(
    conn,
    token: str,
    *,
    now: datetime | None = None,
) -> ResolvedSession | None:
    """Resolve a live token against the database and an active local user."""
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None or current.utcoffset() is None:
        raise SessionStoreError("Session clock must be timezone-aware")
    try:
        row = conn.execute(
            """
            SELECT s.user_id::text, s.created_at, s.expires_at
            FROM app_sessions s
            JOIN app_users u ON u.id = s.user_id AND u.active = TRUE
            WHERE s.session_hash = %s
              AND s.revoked_at IS NULL
              AND s.expires_at > %s
            """,
            (_digest(token), current),
        ).fetchone()
    except SessionStoreError:
        raise
    except Exception as exc:
        raise SessionStoreError("Unable to resolve application session") from exc
    if row is None:
        return None
    return ResolvedSession(user_id=row[0], created_at=row[1], expires_at=row[2])


def revoke_session(conn, token: str, *, now: datetime | None = None) -> bool:
    """Revoke one session. Returns False for unknown/already-revoked tokens."""
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None or current.utcoffset() is None:
        raise SessionStoreError("Session clock must be timezone-aware")
    try:
        cursor = conn.execute(
            """
            UPDATE app_sessions
            SET revoked_at = %s
            WHERE session_hash = %s AND revoked_at IS NULL
            """,
            (current, _digest(token)),
        )
        return getattr(cursor, "rowcount", 0) == 1
    except SessionStoreError:
        raise
    except Exception as exc:
        raise SessionStoreError("Unable to revoke application session") from exc
