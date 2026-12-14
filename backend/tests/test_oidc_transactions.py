from datetime import datetime, timedelta, timezone

import pytest

from app.security.oidc_transactions import (
    OIDCTransactionError,
    create_login_transaction,
    validate_login_transaction,
)


NOW = datetime(2026, 12, 14, 10, 0, tzinfo=timezone.utc)


def test_creates_high_entropy_transaction_and_s256_challenge():
    transaction = create_login_transaction(now=NOW)
    assert len(transaction.state) >= 43
    assert len(transaction.nonce) >= 43
    assert 43 <= len(transaction.code_verifier) <= 128
    assert transaction.code_challenge
    assert "=" not in transaction.code_challenge
    assert transaction.expires_at == NOW + timedelta(minutes=10)


def test_state_validation_returns_transaction_before_expiry():
    transaction = create_login_transaction(now=NOW)
    validated = validate_login_transaction(
        transaction, transaction.state, now=NOW + timedelta(minutes=1)
    )
    assert validated is transaction


def test_rejects_state_mismatch():
    transaction = create_login_transaction(now=NOW)
    with pytest.raises(OIDCTransactionError, match="state mismatch"):
        validate_login_transaction(transaction, "attacker-state", now=NOW)


def test_rejects_expired_transaction():
    transaction = create_login_transaction(now=NOW)
    with pytest.raises(OIDCTransactionError, match="expired"):
        validate_login_transaction(
            transaction, transaction.state, now=transaction.expires_at
        )


def test_rejects_missing_transaction_and_state():
    with pytest.raises(OIDCTransactionError, match="Unknown"):
        validate_login_transaction(None, "state", now=NOW)
    transaction = create_login_transaction(now=NOW)
    with pytest.raises(OIDCTransactionError, match="Missing"):
        validate_login_transaction(transaction, "", now=NOW)


def test_rejects_naive_clock_and_invalid_ttl():
    with pytest.raises(OIDCTransactionError, match="timezone-aware"):
        create_login_transaction(now=datetime(2026, 12, 14, 10, 0))
    with pytest.raises(OIDCTransactionError, match="TTL"):
        create_login_transaction(now=NOW, ttl=timedelta(minutes=11))
    transaction = create_login_transaction(now=NOW)
    with pytest.raises(OIDCTransactionError, match="timezone-aware"):
        validate_login_transaction(transaction, transaction.state, now=datetime(2026, 12, 14, 10, 1))


def test_rejects_future_created_transaction():
    transaction = create_login_transaction(now=NOW + timedelta(minutes=1))
    with pytest.raises(OIDCTransactionError, match="time window"):
        validate_login_transaction(transaction, transaction.state, now=NOW)


def test_rejects_malformed_nonce_and_pkce_verifier():
    from dataclasses import replace

    transaction = create_login_transaction(now=NOW)
    with pytest.raises(OIDCTransactionError, match="nonce"):
        validate_login_transaction(
            replace(transaction, nonce=""), transaction.state, now=NOW
        )
    with pytest.raises(OIDCTransactionError, match="PKCE"):
        validate_login_transaction(
            replace(transaction, code_verifier="!" * 50), transaction.state, now=NOW
        )
    with pytest.raises(OIDCTransactionError, match="PKCE"):
        validate_login_transaction(
            replace(transaction, code_verifier="short"), transaction.state, now=NOW
        )
