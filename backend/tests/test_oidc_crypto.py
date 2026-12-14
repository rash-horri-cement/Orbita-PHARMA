from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa

from app.security import oidc


SETTINGS = oidc.OIDCSettings(
    issuer="https://identity.example.test",
    audience="orbita-pharma",
    jwks_url="https://identity.example.test/.well-known/jwks.json",
)
NONCE = "nonce-from-server-side-login-transaction"


class StaticJWKS:
    def __init__(self, key):
        self.key = key

    def get_signing_key_from_jwt(self, token):
        return SimpleNamespace(key=self.key)


@pytest.fixture()
def signing_keys():
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return private_key, private_key.public_key()


def make_token(private_key, **overrides):
    now = datetime.now(timezone.utc)
    claims = {
        "iss": SETTINGS.issuer,
        "aud": SETTINGS.audience,
        "sub": "provider|user-001",
        "iat": now,
        "nbf": now - timedelta(seconds=1),
        "exp": now + timedelta(minutes=5),
        "nonce": NONCE,
    }
    claims.update(overrides)
    return jwt.encode(claims, private_key, algorithm="RS256")


def verify(token, public_key):
    return oidc.verify_id_token(
        token,
        expected_nonce=NONCE,
        settings=SETTINGS,
        jwks_client=StaticJWKS(public_key),
    )


def test_accepts_real_rsa_signed_token(signing_keys):
    private_key, public_key = signing_keys
    identity = verify(make_token(private_key), public_key)
    assert identity.subject == "provider|user-001"
    assert identity.issuer == SETTINGS.issuer
    assert identity.audience == SETTINGS.audience


def test_rejects_tampered_signature(signing_keys):
    private_key, public_key = signing_keys
    token = make_token(private_key)
    parts = token.split(".")
    parts[2] = ("A" if parts[2][0] != "A" else "B") + parts[2][1:]
    with pytest.raises(oidc.OIDCVerificationError, match="validation failed"):
        verify(".".join(parts), public_key)


@pytest.mark.parametrize(
    "claims",
    [
        {"iss": "https://attacker.example.test"},
        {"aud": "another-application"},
        {"nonce": "different-nonce"},
        {"sub": ""},
        {"exp": datetime.now(timezone.utc) - timedelta(minutes=1)},
    ],
)
def test_rejects_invalid_identity_claims(signing_keys, claims):
    private_key, public_key = signing_keys
    token = make_token(private_key, **claims)
    with pytest.raises(oidc.OIDCVerificationError):
        verify(token, public_key)


def test_rejects_non_string_nonce_claim(signing_keys):
    private_key, public_key = signing_keys
    token = make_token(private_key, nonce=12345)
    with pytest.raises(oidc.OIDCVerificationError, match="nonce mismatch"):
        verify(token, public_key)
