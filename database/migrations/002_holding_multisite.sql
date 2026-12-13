-- Migration 002: holding / multi-site organization model.
-- Draft only. Review authorization, tenancy and data migration before deployment.
CREATE TABLE holding_groups (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 group_code TEXT NOT NULL UNIQUE,
 group_name TEXT NOT NULL,
 active BOOLEAN NOT NULL DEFAULT TRUE,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE holding_group_sites (
 group_id UUID NOT NULL REFERENCES holding_groups(id),
 site_id UUID NOT NULL REFERENCES sites(id),
 added_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 PRIMARY KEY(group_id,site_id),
 UNIQUE(site_id)
);

CREATE TABLE site_kpi_targets (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 site_id UUID NOT NULL REFERENCES sites(id),
 kpi_code TEXT NOT NULL,
 target_value NUMERIC NOT NULL,
 unit TEXT NOT NULL,
 effective_from TIMESTAMPTZ NOT NULL,
 effective_to TIMESTAMPTZ,
 approved_by TEXT NOT NULL,
 approval_reference TEXT NOT NULL,
 CHECK(effective_to IS NULL OR effective_to > effective_from)
);

CREATE TABLE integration_health_events (
 id BIGSERIAL PRIMARY KEY,
 source_id UUID NOT NULL REFERENCES integration_sources(id),
 observed_at TIMESTAMPTZ NOT NULL,
 health_state TEXT NOT NULL CHECK(health_state IN ('healthy','degraded','offline','unknown')),
 latency_ms INTEGER,
 last_source_timestamp TIMESTAMPTZ,
 detail_code TEXT
);
CREATE INDEX integration_health_source_time_idx
 ON integration_health_events(source_id,observed_at DESC);

-- Group-level access must be explicitly granted; do not infer it from site membership.
CREATE TABLE group_user_assignments (
 group_id UUID NOT NULL REFERENCES holding_groups(id),
 user_id UUID NOT NULL REFERENCES app_users(id),
 role_code TEXT NOT NULL CHECK(role_code IN ('group_viewer','group_analyst','group_admin')),
 assigned_by TEXT NOT NULL,
 assigned_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 PRIMARY KEY(group_id,user_id,role_code)
);
