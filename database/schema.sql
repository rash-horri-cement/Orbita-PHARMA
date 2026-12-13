-- ORBITA PHARMA PostgreSQL starter schema.
-- Review, threat-model and validate before production use.
CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE sites (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(), code TEXT NOT NULL UNIQUE,
 name TEXT NOT NULL, timezone TEXT NOT NULL DEFAULT 'UTC',
 active BOOLEAN NOT NULL DEFAULT TRUE, created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE production_areas (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(), site_id UUID NOT NULL REFERENCES sites(id),
 code TEXT NOT NULL, name TEXT NOT NULL,
 domain TEXT NOT NULL CHECK(domain IN ('solid_dose','liquids','sterile_injectables','utilities')),
 UNIQUE(site_id,code)
);
CREATE TABLE production_lines (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(), area_id UUID NOT NULL REFERENCES production_areas(id),
 code TEXT NOT NULL, name TEXT NOT NULL,
 state TEXT NOT NULL DEFAULT 'unknown' CHECK(state IN ('running','idle','stopped','maintenance','unknown')),
 active BOOLEAN NOT NULL DEFAULT TRUE, UNIQUE(area_id,code)
);
CREATE TABLE equipment (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(), line_id UUID REFERENCES production_lines(id),
 asset_code TEXT NOT NULL UNIQUE, name TEXT NOT NULL, equipment_type TEXT,
 criticality TEXT CHECK(criticality IN ('low','medium','high','critical')),
 state TEXT NOT NULL DEFAULT 'unknown' CHECK(state IN ('running','idle','stopped','maintenance','fault','unknown')),
 source_system TEXT, source_asset_id TEXT, active BOOLEAN NOT NULL DEFAULT TRUE
);
CREATE TABLE tag_definitions (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(), equipment_id UUID REFERENCES equipment(id),
 tag_code TEXT NOT NULL UNIQUE, description TEXT NOT NULL, data_type TEXT NOT NULL,
 engineering_unit TEXT, source_system TEXT NOT NULL, source_path TEXT NOT NULL,
 read_only BOOLEAN NOT NULL DEFAULT TRUE, enabled BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE TABLE telemetry_observations (
 id BIGSERIAL PRIMARY KEY, tag_id UUID NOT NULL REFERENCES tag_definitions(id),
 observed_at TIMESTAMPTZ NOT NULL, ingested_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 numeric_value DOUBLE PRECISION, text_value TEXT, quality_code TEXT NOT NULL DEFAULT 'unknown',
 source_sequence TEXT, is_synthetic BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE INDEX telemetry_tag_time_idx ON telemetry_observations(tag_id,observed_at DESC);
CREATE TABLE alarm_events (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(), site_id UUID NOT NULL REFERENCES sites(id),
 equipment_id UUID REFERENCES equipment(id), source_alarm_id TEXT,
 severity TEXT NOT NULL CHECK(severity IN ('info','warning','critical')),
 title TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','acknowledged','cleared')),
 raised_at TIMESTAMPTZ NOT NULL, cleared_at TIMESTAMPTZ, is_synthetic BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE TABLE downtime_events (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(), equipment_id UUID NOT NULL REFERENCES equipment(id),
 started_at TIMESTAMPTZ NOT NULL, ended_at TIMESTAMPTZ, category TEXT NOT NULL,
 reason_code TEXT, notes TEXT, source_system TEXT, is_synthetic BOOLEAN NOT NULL DEFAULT FALSE,
 CHECK(ended_at IS NULL OR ended_at >= started_at)
);
CREATE TABLE batch_references (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(), site_id UUID NOT NULL REFERENCES sites(id),
 line_id UUID REFERENCES production_lines(id), external_batch_ref TEXT NOT NULL,
 product_family TEXT, status TEXT NOT NULL DEFAULT 'unknown', source_system TEXT NOT NULL,
 is_synthetic BOOLEAN NOT NULL DEFAULT FALSE, UNIQUE(site_id,source_system,external_batch_ref)
);
CREATE TABLE quality_event_references (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(), site_id UUID NOT NULL REFERENCES sites(id),
 external_event_ref TEXT NOT NULL, event_type TEXT NOT NULL, status TEXT NOT NULL,
 opened_at TIMESTAMPTZ, source_system TEXT NOT NULL, is_synthetic BOOLEAN NOT NULL DEFAULT FALSE,
 UNIQUE(site_id,source_system,external_event_ref)
);
CREATE TABLE environmental_observations (
 id BIGSERIAL PRIMARY KEY, site_id UUID NOT NULL REFERENCES sites(id), area_code TEXT NOT NULL,
 parameter TEXT NOT NULL, value NUMERIC NOT NULL, unit TEXT NOT NULL,
 observed_at TIMESTAMPTZ NOT NULL, quality_code TEXT NOT NULL DEFAULT 'unknown',
 is_synthetic BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE TABLE utility_observations (
 id BIGSERIAL PRIMARY KEY, site_id UUID NOT NULL REFERENCES sites(id),
 utility_type TEXT NOT NULL, meter_code TEXT NOT NULL, value NUMERIC NOT NULL,
 unit TEXT NOT NULL, observed_at TIMESTAMPTZ NOT NULL, is_synthetic BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE TABLE app_users (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(), external_identity TEXT NOT NULL UNIQUE,
 display_name TEXT NOT NULL, active BOOLEAN NOT NULL DEFAULT TRUE
);
CREATE TABLE app_roles (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(), role_code TEXT NOT NULL UNIQUE, role_name TEXT NOT NULL
);
CREATE TABLE user_role_assignments (
 user_id UUID NOT NULL REFERENCES app_users(id), role_id UUID NOT NULL REFERENCES app_roles(id),
 site_id UUID REFERENCES sites(id), PRIMARY KEY(user_id,role_id,site_id)
);
CREATE TABLE audit_events (
 id BIGSERIAL PRIMARY KEY, actor_identity TEXT NOT NULL, action TEXT NOT NULL,
 entity_type TEXT NOT NULL, entity_id TEXT, occurred_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 reason TEXT, before_state JSONB, after_state JSONB, correlation_id TEXT
);
