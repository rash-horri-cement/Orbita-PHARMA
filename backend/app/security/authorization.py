"""Fail-closed authorization evaluator.

Framework- and database-agnostic. Callers must build AuthorizationSnapshot from
a verified OIDC subject and fresh server-side database records. Never construct
it from browser headers, query parameters or request JSON.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Mapping


@dataclass(frozen=True)
class RoleGrant:
    role_code: str
    scope_type: str
    scope_id: str | None = None
    active: bool = True
    expires_at: datetime | None = None


@dataclass(frozen=True)
class AuthorizationSnapshot:
    subject: str
    user_active: bool
    grants: tuple[RoleGrant, ...] = ()
    active_roles: frozenset[str] = frozenset()
    role_permissions: Mapping[str, frozenset[str]] = field(default_factory=dict)
    active_sites: frozenset[str] = frozenset()
    active_groups: frozenset[str] = frozenset()
    site_groups: Mapping[str, str] = field(default_factory=dict)


def is_authorized(
    snapshot: AuthorizationSnapshot | None,
    permission: str,
    *,
    site_id: str | None = None,
    group_id: str | None = None,
    now: datetime | None = None,
) -> bool:
    """Return True only when an active role grants permission at exact scope."""
    if snapshot is None or not isinstance(snapshot.subject, str) or not snapshot.subject.strip() or not snapshot.user_active:
        return False
    if not isinstance(permission, str) or not permission.strip() or (site_id is not None and group_id is not None):
        return False

    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None or current.utcoffset() is None:
        return False
    if site_id is not None and site_id not in snapshot.active_sites:
        return False
    if group_id is not None and group_id not in snapshot.active_groups:
        return False

    for grant in snapshot.grants:
        if not grant.active or grant.role_code not in snapshot.active_roles:
            continue
        if grant.expires_at is not None:
            if grant.expires_at.tzinfo is None or grant.expires_at <= current:
                continue
        if permission not in snapshot.role_permissions.get(grant.role_code, frozenset()):
            continue

        if grant.scope_type == "global" and grant.scope_id is None:
            return True
        if grant.scope_type == "site" and grant.scope_id is not None:
            if site_id == grant.scope_id and group_id is None:
                return True
        if grant.scope_type == "group" and grant.scope_id is not None:
            if grant.scope_id not in snapshot.active_groups:
                continue
            if group_id == grant.scope_id and site_id is None:
                return True
            if site_id is not None and snapshot.site_groups.get(site_id) == grant.scope_id:
                return True

    return False
