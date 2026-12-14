"""PostgreSQL adapter for server-side authorization metadata.

The caller MUST pass an already verified OIDC subject and a trusted database
connection. This module does not validate tokens or accept browser role claims.
"""
from __future__ import annotations

from app.security.authorization import (
    AuthorizationSnapshot,
    RoleGrant,
)


def load_authorization_snapshot(conn, verified_subject: str) -> AuthorizationSnapshot | None:
    """Load a fresh authorization snapshot for an authenticated external subject.

    Returns None when the subject has no local app_users record. The caller
    should use a short-lived request-scoped connection and fail closed on errors.
    """
    if not isinstance(verified_subject, str) or not verified_subject.strip():
        return None

    user = conn.execute(
        """
        SELECT id::text, external_identity, active
        FROM app_users
        WHERE external_identity = %s
        """,
        (verified_subject,),
    ).fetchone()
    if user is None:
        return None

    user_id, subject, user_active = user

    grant_rows = conn.execute(
        """
        SELECT r.role_code,
               CASE
                 WHEN ura.site_id IS NOT NULL THEN 'site'
                 WHEN ura.group_id IS NOT NULL THEN 'group'
                 ELSE 'global'
               END AS scope_type,
               COALESCE(ura.site_id, ura.group_id)::text AS scope_id,
               ura.active,
               ura.expires_at
        FROM user_role_assignments ura
        JOIN app_roles r ON r.id = ura.role_id
        WHERE ura.user_id = %s
        """,
        (user_id,),
    ).fetchall()

    grants = tuple(
        RoleGrant(
            role_code=row[0],
            scope_type=row[1],
            scope_id=row[2],
            active=bool(row[3]),
            expires_at=row[4],
        )
        for row in grant_rows
    )

    role_rows = conn.execute(
        "SELECT role_code FROM app_roles WHERE active = TRUE"
    ).fetchall()
    active_roles = frozenset(row[0] for row in role_rows)

    permission_rows = conn.execute(
        """
        SELECT DISTINCT r.role_code, p.permission_code
        FROM user_role_assignments ura
        JOIN app_roles r ON r.id = ura.role_id AND r.active = TRUE
        JOIN role_permissions rp ON rp.role_id = r.id
        JOIN app_permissions p ON p.id = rp.permission_id
        WHERE ura.user_id = %s AND ura.active = TRUE
          AND (ura.expires_at IS NULL OR ura.expires_at > now())
        """,
        (user_id,),
    ).fetchall()
    permission_map: dict[str, set[str]] = {}
    for role_code, permission_code in permission_rows:
        permission_map.setdefault(role_code, set()).add(permission_code)

    active_sites = frozenset(
        row[0] for row in conn.execute(
            "SELECT id::text FROM sites WHERE active = TRUE"
        ).fetchall()
    )
    active_groups = frozenset(
        row[0] for row in conn.execute(
            "SELECT id::text FROM holding_groups WHERE active = TRUE"
        ).fetchall()
    )
    site_groups = {
        site_id: group_id
        for site_id, group_id in conn.execute(
            """
            SELECT hgs.site_id::text, hgs.group_id::text
            FROM holding_group_sites hgs
            JOIN sites s ON s.id = hgs.site_id AND s.active = TRUE
            JOIN holding_groups hg ON hg.id = hgs.group_id AND hg.active = TRUE
            """
        ).fetchall()
    }

    return AuthorizationSnapshot(
        subject=subject,
        user_active=bool(user_active),
        grants=grants,
        active_roles=active_roles,
        role_permissions={
            role: frozenset(codes) for role, codes in permission_map.items()
        },
        active_sites=active_sites,
        active_groups=active_groups,
        site_groups=site_groups,
    )
