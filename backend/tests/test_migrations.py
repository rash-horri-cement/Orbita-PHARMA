"""Disposable PostgreSQL migration smoke test; skipped without DATABASE_URL."""
import os
from pathlib import Path

import psycopg
import pytest

from app.security.authorization import is_authorized
from app.security.authorization_repository import load_authorization_snapshot

DATABASE_URL = os.getenv("DATABASE_URL")
pytestmark = pytest.mark.skipif(not DATABASE_URL, reason="DATABASE_URL is not configured")

ROOT = Path(__file__).resolve().parents[2]
SQL_FILES = [
    ROOT / "database" / "schema.sql",
    ROOT / "database" / "migrations" / "001_monitoring_extensions.sql",
    ROOT / "database" / "migrations" / "002_holding_multisite.sql",
    ROOT / "database" / "migrations" / "002_scoped_rbac_audit_hardening.sql",
    ROOT / "database" / "migrations" / "003_environment_utilities.sql",
    ROOT / "database" / "migrations" / "004_security_access_audit.sql",
    ROOT / "database" / "migrations" / "005_seed_roles_permissions.sql",
    ROOT / "database" / "migrations" / "006_oidc_login_transactions.sql",
    ROOT / "database" / "migrations" / "007_app_sessions.sql",
]


def test_full_schema_and_migrations_apply_and_audit_is_append_only():
    with psycopg.connect(DATABASE_URL, autocommit=True) as conn:
        conn.execute("DROP SCHEMA IF EXISTS public CASCADE")
        conn.execute("CREATE SCHEMA public")
        for sql_file in SQL_FILES:
            # Scripts contain trusted repository SQL and no client parameters.
            conn.execute(sql_file.read_text(encoding="utf-8"), prepare=False)

        expected = {
            "sites", "production_areas", "production_lines", "equipment",
            "telemetry_observations", "integration_sources", "holding_groups",
            "holding_group_sites", "environmental_zones", "utility_meters",
            "app_permissions", "role_permissions", "user_role_assignments",
            "integration_endpoint_metadata", "audit_event_reviews",
            "oidc_login_transactions", "app_sessions",
        }
        actual = {
            row[0] for row in conn.execute(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = 'public' AND table_type = 'BASE TABLE'"
            ).fetchall()
        }
        assert expected <= actual

        assert conn.execute("SELECT count(*) FROM app_roles").fetchone()[0] == 8
        assert conn.execute("SELECT count(*) FROM app_permissions").fetchone()[0] >= 15
        assert conn.execute("SELECT count(*) FROM role_permissions").fetchone()[0] >= 30

        # A group-scoped role grant must be representable without a site_id.
        user_id = conn.execute(
            "INSERT INTO app_users(external_identity, display_name) "
            "VALUES ('migration-test-user', 'Migration test') RETURNING id"
        ).fetchone()[0]
        role_id = conn.execute(
            "SELECT id FROM app_roles WHERE role_code='group_viewer'"
        ).fetchone()[0]
        group_id = conn.execute(
            "INSERT INTO holding_groups(group_code, group_name) "
            "VALUES ('migration-test-group', 'Migration test group') RETURNING id"
        ).fetchone()[0]
        conn.execute(
            "INSERT INTO user_role_assignments(user_id, role_id, group_id) "
            "VALUES (%s, %s, %s)", (user_id, role_id, group_id)
        )

        site_id = conn.execute(
            "INSERT INTO sites(code, name) VALUES ('migration-test-site', 'Migration test site') "
            "RETURNING id"
        ).fetchone()[0]
        with pytest.raises(psycopg.errors.CheckViolation):
            with conn.transaction():
                conn.execute(
                    "INSERT INTO user_role_assignments(user_id, role_id, site_id, group_id) "
                    "VALUES (%s, %s, %s, %s)",
                    (user_id, role_id, site_id, group_id),
                )

        conn.execute(
            "INSERT INTO holding_group_sites(group_id, site_id) VALUES (%s, %s)",
            (group_id, site_id),
        )
        other_site_id = conn.execute(
            "INSERT INTO sites(code, name) VALUES ('migration-test-other', 'Other site') RETURNING id"
        ).fetchone()[0]
        auth = load_authorization_snapshot(conn, "migration-test-user")
        assert auth is not None
        assert is_authorized(auth, "dashboard.read", site_id=str(site_id))
        assert not is_authorized(auth, "dashboard.read", site_id=str(other_site_id))
        assert not is_authorized(auth, "events.acknowledge", site_id=str(site_id))

        conn.execute(
            "INSERT INTO audit_events(actor_identity, action, entity_type) "
            "VALUES ('migration-test', 'CREATE', 'test_record')"
        )
        audit_id = conn.execute(
            "SELECT max(id) FROM audit_events WHERE actor_identity='migration-test'"
        ).fetchone()[0]

        with pytest.raises(psycopg.errors.RaiseException):
            with conn.transaction():
                conn.execute(
                    "UPDATE audit_events SET action='ALTER' WHERE id=%s", (audit_id,)
                )
        with pytest.raises(psycopg.errors.RaiseException):
            with conn.transaction():
                conn.execute("DELETE FROM audit_events WHERE id=%s", (audit_id,))

        assert conn.execute(
            "SELECT action FROM audit_events WHERE id=%s", (audit_id,)
        ).fetchone()[0] == "CREATE"
