"""Strict OIDC ID-token verification.

This module verifies an ID token only. It does not implement authorization-code
flow, browser sessions, CSRF/state storage, logout or FastAPI route protection.
The caller must validate the login transaction and provide its expected nonce.
"""
from __future__ import annotations

import hmac
import os
from dataclasses import dataclass
from typing import Any, Mapping

import jwt
from jwt import PyJWKClient
from jwt.exceptions import PyJWTError


class OIDCVerificationError(Exception):
    """Raised when OIDC configuration or an ID token cannot be trusted."""


@dataclass(frozen=True)
class OIDCSettings:
    issuer: str
    audience: str
    jwks_url: str

    @classmethod
    def from_env(cls) -> "OIDCSettings":
        issuer = os.getenv("OIDC_ISSUER", "").strip()
        audience = os.getenv("OIDC_AUDIENCE", "").strip()
        jwks_url = os.getenv("OIDC_JWKS_URL", "").strip()
        if not issuer or not audience or not jwks_url:
            raise OIDCVerificationError(
                "OIDC_ISSUER, OIDC_AUDIENCE and OIDC_JWKS_URL must be configured"
            )
        if not issuer.startswith("https://") or not jwks_url.startswith("https://"):
            raise OIDCVerificationError("OIDC issuer and JWKS URL must use HTTPS")
        return cls(issuer=issuer, audience=audience, jwks_url=jwks_url)


@dataclass(frozen=True)
class VerifiedIdentity:
    subject: str
    issuer: str
    audience: str
    claims: Mapping[str, Any]


def verify_id_token(
    token: str,
    *,
    expected_nonce: str,
    settings: OIDCSettings,
    jwks_client: Any | None = None,
) -> VerifiedIdentity:
    """Verify signature, issuer, audience, time claims, subject and nonce.

    expected_nonce must come from the server-side login transaction, not from
    an untrusted request parameter.
    """
    if not isinstance(token, str) or not token.strip():
        raise OIDCVerificationError("Missing ID token")
    if not isinstance(expected_nonce, str) or not expected_nonce:
        raise OIDCVerificationError("Missing server-side OIDC nonce")
    if not settings.issuer.startswith("https://") or not settings.jwks_url.startswith("https://"):
        raise OIDCVerificationError("OIDC endpoints must use HTTPS")

    client = jwks_client or PyJWKClient(
        settings.jwks_url,
        cache_jwk_set=True,
        cache_keys=True,
        lifespan=300,
        timeout=5,
    )
    try:
        signing_key = client.get_signing_key_from_jwt(token).key
        claims = jwt.decode(
            token,
            signing_key,
            algorithms=["RS256", "ES256"],
            audience=settings.audience,
            issuer=settings.issuer,
            leeway=30,
            options={
                "require": ["exp", "iat", "iss", "sub", "aud", "nonce"],
                "verify_signature": True,
                "verify_exp": True,
                "verify_iat": True,
                "verify_nbf": True,
                "verify_iss": True,
                "verify_aud": True,
            },
        )
    except (PyJWTError, ValueError, TypeError) as exc:
        raise OIDCVerificationError("ID token validation failed") from exc
    except Exception as exc:
        raise OIDCVerificationError(
            "Unable to retrieve a trusted OIDC signing key"
        ) from exc

    nonce_claim = claims.get("nonce")
    if not isinstance(nonce_claim, str) or not hmac.compare_digest(nonce_claim, expected_nonce):
        raise OIDCVerificationError("OIDC nonce mismatch")

    audiences = claims.get("aud")
    if isinstance(audiences, str):
        audience_values = [audiences]
    elif isinstance(audiences, list) and all(isinstance(item, str) for item in audiences):
        audience_values = audiences
    else:
        raise OIDCVerificationError("Invalid audience claim")

    if len(audience_values) > 1 and claims.get("azp") != settings.audience:
        raise OIDCVerificationError("Invalid authorized party claim")
    if "azp" in claims and claims.get("azp") != settings.audience:
        raise OIDCVerificationError("Invalid authorized party claim")

    subject = claims.get("sub")
    if not isinstance(subject, str) or not subject.strip():
        raise OIDCVerificationError("Invalid subject claim")

    return VerifiedIdentity(
        subject=subject,
        issuer=settings.issuer,
        audience=settings.audience,
        claims=claims,
    )
