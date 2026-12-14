from datetime import datetime, timedelta, timezone

import pytest

from app.security.sessions import (
    SessionStoreError,
    create_session,
    resolve_session,
    revoke_session,
)


NOW = datetime(2026, 12, 14, 10, 0, tzinfo=timezone.utc)
USER_ID = "7f9a0f4e-9f4b-4a14-8f5a-8e4a4b9c9a11"


class Cursor:
    def __init__(self, row=None, rowcount=1):
        self._row = row
        self.rowcount = rowcount

    def fetchone(self):
        return self._row


class FakeConnection:
    def __init__(self):
        self.rows = {}
        self.user_active = True

    def execute(self, query, params):
        sql = " ".join(query.split())
        if sql.startswith("INSERT INTO app_sessions"):
            digest, user_id, created, expires, selected_user = params
            if selected_user != USER_ID or not self.user_active:
                return Cursor(rowcount=0)
            self.rows[digest] = {
                "user_id": user_id, "created_at": created, "expires_at": expires,
                "revoked_at": None,
            }
            return Cursor(rowcount=1)
        if sql.startswith("SELECT s.user_id"):
            digest, now = params
            row = self.rows.get(digest)
            if (not row or row["revoked_at"] is not None or row["expires_at"] <= now
                    or not self.user_active):
                return Cursor()
            return Cursor((row["user_id"], row["created_at"], row["expires_at"]))
        if sql.startswith("UPDATE app_sessions"):
            now, digest = params
            row = self.rows.get(digest)
            if not row or row["revoked_at"] is not None:
                return Cursor(rowcount=0)
            row["revoked_at"] = now
            return Cursor(rowcount=1)
        raise AssertionError("Unexpected SQL")


def test_session_token_is_not_stored_and_resolves():
    conn = FakeConnection()
    created = create_session(conn, USER_ID, now=NOW)
    assert created.token
    assert created.token.encode() not in repr(conn.rows).encode()
    assert len(next(iter(conn.rows))) == 32
    resolved = resolve_session(conn, created.token, now=NOW + timedelta(minutes=1))
    assert resolved.user_id == USER_ID
    assert resolved.expires_at == created.expires_at


def test_revocation_is_immediate_and_idempotent():
    conn = FakeConnection()
    created = create_session(conn, USER_ID, now=NOW)
    assert revoke_session(conn, created.token, now=NOW + timedelta(minutes=1))
    assert resolve_session(conn, created.token, now=NOW + timedelta(minutes=2)) is None
    assert not revoke_session(conn, created.token, now=NOW + timedelta(minutes=2))


def test_expired_or_inactive_user_session_is_rejected():
    conn = FakeConnection()
    created = create_session(conn, USER_ID, now=NOW, ttl=timedelta(minutes=1))
    assert resolve_session(conn, created.token, now=created.expires_at) is None
    conn.user_active = False
    assert resolve_session(conn, created.token, now=NOW) is None


def test_invalid_clock_ttl_and_token_fail_closed():
    conn = FakeConnection()
    with pytest.raises(SessionStoreError, match="timezone-aware"):
        create_session(conn, USER_ID, now=datetime(2026, 12, 14))
    with pytest.raises(SessionStoreError, match="at most 12 hours"):
        create_session(conn, USER_ID, now=NOW, ttl=timedelta(days=1))
    with pytest.raises(SessionStoreError, match="Invalid session token"):
        resolve_session(conn, "short", now=NOW)
