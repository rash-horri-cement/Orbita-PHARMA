from types import SimpleNamespace

import pytest

from app.security import oidc


class FakeJWKS:
    def get_signing_key_from_jwt(self, token):
        assert token == "signed-id-token"
        return SimpleNamespace(key="trusted-test-key")


SETTINGS = oidc.OIDCSettings(
    issuer="https://identity.example.test",
    audience="orbita-pharma",
    jwks_url="https://identity.example.test/.well-known/jwks.json",
)


def valid_claims(**overrides):
    claims = {
        "iss": SETTINGS.issuer,
        "aud": SETTINGS.audience,
        "sub": "provider|user-001",
        "iat": 1_800_000_000,
        "exp": 1_800_000_300,
        "nonce": "server-generated-nonce",
    }
    claims.update(overrides)
    return claims


def test_verifies_token_and_returns_immutable_identity(monkeypatch):
    captured = {}

    def fake_decode(token, key, **kwargs):
        captured.update({"token": token, "key": key, **kwargs})
        return valid_claims()

    monkeypatch.setattr(oidc.jwt, "decode", fake_decode)
    identity = oidc.verify_id_token(
        "signed-id-token",
        expected_nonce="server-generated-nonce",
        settings=SETTINGS,
        jwks_client=FakeJWKS(),
    )
    assert identity.subject == "provider|user-001"
    assert identity.issuer == SETTINGS.issuer
    assert captured["algorithms"] == ["RS256", "ES256"]
    assert captured["options"]["verify_signature"] is True
    assert "exp" in captured["options"]["require"]


def test_rejects_nonce_mismatch(monkeypatch):
    monkeypatch.setattr(oidc.jwt, "decode", lambda *args, **kwargs: valid_claims())
    with pytest.raises(oidc.OIDCVerificationError, match="nonce mismatch"):
        oidc.verify_id_token(
            "signed-id-token",
            expected_nonce="different-nonce",
            settings=SETTINGS,
            jwks_client=FakeJWKS(),
        )


def test_rejects_multiple_audiences_without_matching_azp(monkeypatch):
    monkeypatch.setattr(
        oidc.jwt, "decode",
        lambda *args, **kwargs: valid_claims(aud=[SETTINGS.audience, "other-client"]),
    )
    with pytest.raises(oidc.OIDCVerificationError, match="authorized party"):
        oidc.verify_id_token(
            "signed-id-token",
            expected_nonce="server-generated-nonce",
            settings=SETTINGS,
            jwks_client=FakeJWKS(),
        )


def test_rejects_missing_nonce_and_non_https_configuration():
    with pytest.raises(oidc.OIDCVerificationError, match="nonce"):
        oidc.verify_id_token(
            "signed-id-token", expected_nonce="", settings=SETTINGS,
            jwks_client=FakeJWKS(),
        )
    insecure = oidc.OIDCSettings(
        issuer="http://identity.example.test",
        audience="orbita-pharma",
        jwks_url="http://identity.example.test/jwks",
    )
    with pytest.raises(oidc.OIDCVerificationError, match="HTTPS"):
        oidc.verify_id_token(
            "signed-id-token", expected_nonce="nonce", settings=insecure,
            jwks_client=FakeJWKS(),
        )
