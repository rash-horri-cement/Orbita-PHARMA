from datetime import datetime, timedelta, timezone

import pytest
from cryptography.fernet import Fernet

from app.security.oidc_transaction_store import (
    OIDCTransactionStoreError,
    consume_login_transaction,
    store_login_transaction,
)
from app.security.oidc_transactions import create_login_transaction


class FakeCursor:
    def __init__(self):
        self.row = None

    def fetchone(self):
        return self.row


class FakeConnection:
    def __init__(self):
        self.records = {}
        self.cursor = FakeCursor()

    def execute(self, query, params):
        if query.lstrip().startswith("INSERT"):
            state_hash, encrypted, created_at, expires_at = params
            if state_hash in self.records:
                raise RuntimeError("duplicate state digest")
            self.records[state_hash] = (encrypted, created_at, expires_at)
            self.cursor.row = None
        elif query.lstrip().startswith("DELETE"):
            state_hash, = params
            self.cursor.row = self.records.pop(state_hash, None)
        else:
            raise AssertionError("Unexpected SQL")
        return self.cursor


NOW = datetime(2026, 12, 14, 10, 0, tzinfo=timezone.utc)


def test_persists_encrypted_payload_and_consumes_once():
    key = Fernet.generate_key()
    conn = FakeConnection()
    transaction = create_login_transaction(now=NOW)
    store_login_transaction(conn, transaction, encryption_key=key)

    state_hash = next(iter(conn.records))
    encrypted = conn.records[state_hash][0]
    assert transaction.nonce.encode() not in encrypted
    assert transaction.code_verifier.encode() not in encrypted

    consumed = consume_login_transaction(
        conn, transaction.state, encryption_key=key, now=NOW + timedelta(minutes=1)
    )
    assert consumed.nonce == transaction.nonce
    assert consumed.code_verifier == transaction.code_verifier
    assert not conn.records

    with pytest.raises(OIDCTransactionStoreError, match="Unknown or already consumed"):
        consume_login_transaction(
            conn, transaction.state, encryption_key=key, now=NOW + timedelta(minutes=1)
        )


def test_rejects_wrong_encryption_key_and_consumes_row():
    key = Fernet.generate_key()
    wrong_key = Fernet.generate_key()
    conn = FakeConnection()
    transaction = create_login_transaction(now=NOW)
    store_login_transaction(conn, transaction, encryption_key=key)

    with pytest.raises(OIDCTransactionStoreError, match="cannot be decrypted"):
        consume_login_transaction(
            conn, transaction.state, encryption_key=wrong_key, now=NOW + timedelta(seconds=1)
        )
    assert not conn.records


def test_expired_transaction_is_consumed_and_rejected():
    key = Fernet.generate_key()
    conn = FakeConnection()
    transaction = create_login_transaction(now=NOW)
    store_login_transaction(conn, transaction, encryption_key=key)

    with pytest.raises(OIDCTransactionStoreError, match="expired"):
        consume_login_transaction(
            conn, transaction.state, encryption_key=key, now=transaction.expires_at
        )
    assert not conn.records


def test_unknown_state_and_missing_encryption_key_fail_closed(monkeypatch):
    monkeypatch.delenv("OIDC_TRANSACTION_ENCRYPTION_KEY", raising=False)
    conn = FakeConnection()
    with pytest.raises(OIDCTransactionStoreError, match="Unknown"):
        consume_login_transaction(conn, "unknown-state", encryption_key=Fernet.generate_key(), now=NOW)

    transaction = create_login_transaction(now=NOW)
    with pytest.raises(OIDCTransactionStoreError, match="not configured"):
        store_login_transaction(conn, transaction, encryption_key=None)
