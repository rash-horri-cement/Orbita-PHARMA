"""Fail-closed FastAPI dependency factory for protected API routes.

A trusted authentication middleware must place a VerifiedIdentity on
request.state.verified_identity after completing the OIDC login/session checks.
A trusted database lifecycle must place a request-scoped connection on
request.state.db_connection. Neither value may come from browser input.
"""
from __future__ import annotations

from collections.abc import Callable

from fastapi import HTTPException, Request, status

from app.security.authorization import is_authorized
from app.security.authorization_repository import load_authorization_snapshot
from app.security.oidc import VerifiedIdentity


def require_permission(permission: str) -> Callable:
    """Return a FastAPI dependency that enforces a permission at route scope.

    Routes must pass a server-resolved site_id or group_id. Missing identity,
    database connection, unknown user, denied permission or DB failure all
    fail closed. No header/query/body identity fallback is permitted.
    """
    if not isinstance(permission, str) or not permission.strip():
        raise ValueError("permission must be a non-empty string")

    def dependency(
        request: Request,
        site_id: str | None = None,
        group_id: str | None = None,
    ) -> VerifiedIdentity:
        identity = getattr(request.state, "verified_identity", None)
        if not isinstance(identity, VerifiedIdentity):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"code": "AUTHENTICATION_REQUIRED"},
                headers={"WWW-Authenticate": "Bearer"},
            )

        if site_id is not None and group_id is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"code": "AMBIGUOUS_AUTHORIZATION_SCOPE"},
            )

        connection = getattr(request.state, "db_connection", None)
        if connection is None:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail={"code": "AUTHORIZATION_STORE_UNAVAILABLE"},
            )

        try:
            snapshot = load_authorization_snapshot(connection, identity.subject)
            allowed = is_authorized(
                snapshot,
                permission,
                site_id=site_id,
                group_id=group_id,
            )
        except Exception as exc:
            # Do not expose DB internals or continue without authorization.
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail={"code": "AUTHORIZATION_CHECK_FAILED"},
            ) from exc

        if not allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={"code": "PERMISSION_DENIED"},
            )
        return identity

    return dependency
