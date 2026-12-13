"""Disposable PostgreSQL migration smoke test; skipped without DATABASE_URL."""
import os
from pathlib import Path

import psycopg
import pytest

DATABASE_URL = os.getenv("DATABASE_URL")
pytestmark = pytest.mark.skipif(not DATABASE_URL, reason="DATABASE_URL is not configured")

ROOT = Path(__file__).resolve().parents[2]
SQL_FILES = [
    ROOT / "database" / "schema.sql",
    ROOT / "database" / "migrations" / "001_monitoring_extensions.sql",
    ROOT / "database" / "migrations" / "002_holding_multisite.sql",
    ROOT / "database" / "migrations" / "003_environment_utilities.sql",
    ROOT / "database" / "migrations" / "004_security_access_audit.sql",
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
            "environmental_zones", "utility_meters", "app_permissions",
            "access_scope_grants", "integration_endpoint_metadata",
            "audit_event_reviews",
        }
        actual = {
            row[0] for row in conn.execute(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = 'public' AND table_type = 'BASE TABLE'"
            ).fetchall()
        }
        assert expected <= actual

        permission_count = conn.execute(
            "SELECT count(*) FROM app_permissions"
        ).fetchone()[0]
        assert permission_count >= 10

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
