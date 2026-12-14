from datetime import datetime, timezone

from app.security.authorization import AuthorizationSnapshot, RoleGrant, is_authorized

NOW = datetime(2026, 12, 14, 10, 0, tzinfo=timezone.utc)


def snapshot(*, grants=None, user_active=True, active_roles=None,
             role_permissions=None, active_sites=None, active_groups=None,
             site_groups=None):
    return AuthorizationSnapshot(
        subject="oidc|user-123",
        user_active=user_active,
        grants=tuple(grants or ()),
        active_roles=frozenset({"site_operations"} if active_roles is None else active_roles),
        role_permissions=role_permissions or {
            "site_operations": frozenset({"dashboard.read", "events.read"}),
            "group_viewer": frozenset({"dashboard.read"}),
            "platform_security_admin": frozenset({"users.manage"}),
        },
        active_sites=frozenset(active_sites or {"site-a", "site-b"}),
        active_groups=frozenset(active_groups or {"group-1"}),
        site_groups=site_groups or {"site-a": "group-1"},
    )


def test_missing_or_inactive_identity_is_denied():
    grant = RoleGrant("site_operations", "site", "site-a")
    assert not is_authorized(None, "dashboard.read", site_id="site-a", now=NOW)
    assert not is_authorized(snapshot(grants=[grant], user_active=False),
                             "dashboard.read", site_id="site-a", now=NOW)


def test_site_grant_is_limited_to_exact_site():
    auth = snapshot(grants=[RoleGrant("site_operations", "site", "site-a")])
    assert is_authorized(auth, "dashboard.read", site_id="site-a", now=NOW)
    assert not is_authorized(auth, "dashboard.read", site_id="site-b", now=NOW)


def test_group_grant_only_reaches_explicitly_mapped_sites():
    auth = snapshot(grants=[RoleGrant("group_viewer", "group", "group-1")],
                    active_roles={"group_viewer"})
    assert is_authorized(auth, "dashboard.read", site_id="site-a", now=NOW)
    assert not is_authorized(auth, "dashboard.read", site_id="site-b", now=NOW)


def test_group_grant_can_read_group_scope_but_not_other_group():
    auth = snapshot(grants=[RoleGrant("group_viewer", "group", "group-1")],
                    active_roles={"group_viewer"},
                    active_groups={"group-1", "group-2"})
    assert is_authorized(auth, "dashboard.read", group_id="group-1", now=NOW)
    assert not is_authorized(auth, "dashboard.read", group_id="group-2", now=NOW)


def test_global_grant_must_be_explicit():
    auth = snapshot(
        grants=[RoleGrant("platform_security_admin", "global")],
        active_roles={"platform_security_admin"},
        role_permissions={"platform_security_admin": frozenset({"users.manage"})},
    )
    assert is_authorized(auth, "users.manage", site_id="site-a", now=NOW)
    assert not is_authorized(auth, "dashboard.read", site_id="site-a", now=NOW)


def test_expired_or_inactive_grants_are_denied():
    expired = RoleGrant("site_operations", "site", "site-a", expires_at=NOW)
    inactive = RoleGrant("site_operations", "site", "site-a", active=False)
    assert not is_authorized(snapshot(grants=[expired]), "dashboard.read",
                             site_id="site-a", now=NOW)
    assert not is_authorized(snapshot(grants=[inactive]), "dashboard.read",
                             site_id="site-a", now=NOW)


def test_inactive_role_and_unknown_site_are_denied():
    grant = RoleGrant("site_operations", "site", "site-a")
    assert not is_authorized(snapshot(grants=[grant], active_roles=set()),
                             "dashboard.read", site_id="site-a", now=NOW)
    assert not is_authorized(snapshot(grants=[grant]), "dashboard.read",
                             site_id="not-registered", now=NOW)


def test_bad_scope_and_naive_time_fail_closed():
    malformed = RoleGrant("site_operations", "site")
    assert not is_authorized(snapshot(grants=[malformed]), "dashboard.read",
                             site_id="site-a", now=NOW)
    grant = RoleGrant("site_operations", "site", "site-a")
    assert not is_authorized(snapshot(grants=[grant]), "dashboard.read",
                             site_id="site-a",
                             now=datetime(2026, 12, 14, 10, 0))
    assert not is_authorized(snapshot(grants=[grant]), "dashboard.read",
                             site_id="site-a", group_id="group-1", now=NOW)


def test_blank_subject_and_permission_are_denied():
    grant = RoleGrant("site_operations", "site", "site-a")
    blank_subject = AuthorizationSnapshot(
        subject="   ",
        user_active=True,
        grants=(grant,),
        active_roles=frozenset({"site_operations"}),
        role_permissions={"site_operations": frozenset({"dashboard.read"})},
        active_sites=frozenset({"site-a"}),
    )
    auth = snapshot(grants=[grant])
    assert not is_authorized(blank_subject, "dashboard.read", site_id="site-a", now=NOW)
    assert not is_authorized(auth, "   ", site_id="site-a", now=NOW)
