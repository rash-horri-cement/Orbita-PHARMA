-- ORBITA PHARMA monitoring extensions (prototype schema migration).
-- Apply only in a controlled development database after review.
-- This migration adds monitoring metadata; it does not connect to or control OT equipment.

CREATE TABLE integration_sources (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 site_id UUID NOT NULL REFERENCES sites(id),
 source_code TEXT NOT NULL,
 source_type TEXT NOT NULL CHECK(source_type IN ('scada','historian','opc_ua_gateway','mes','bms','ems','manual_import')),
 endpoint_alias TEXT NOT NULL,
 connection_mode TEXT NOT NULL DEFAULT 'read_only' CHECK(connection_mode IN ('read_only','offline_import')),
 enabled BOOLEAN NOT NULL DEFAULT FALSE,
 last_success_at TIMESTAMPTZ,
 last_error_at TIMESTAMPTZ,
 last_error_summary TEXT,
 UNIQUE(site_id,source_code)
);

CREATE TABLE production_stages (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 area_id UUID NOT NULL REFERENCES production_areas(id),
 stage_code TEXT NOT NULL,
 stage_name TEXT NOT NULL,
 sequence_no INTEGER NOT NULL,
 description TEXT,
 UNIQUE(area_id,stage_code),
 UNIQUE(area_id,sequence_no)
);

CREATE TABLE line_stage_assignments (
 line_id UUID NOT NULL REFERENCES production_lines(id),
 stage_id UUID NOT NULL REFERENCES production_stages(id),
 sequence_no INTEGER NOT NULL,
 PRIMARY KEY(line_id,stage_id),
 UNIQUE(line_id,sequence_no)
);

CREATE TABLE equipment_state_events (
 id BIGSERIAL PRIMARY KEY,
 equipment_id UUID NOT NULL REFERENCES equipment(id),
 previous_state TEXT,
 current_state TEXT NOT NULL CHECK(current_state IN ('running','idle','stopped','maintenance','fault','unknown')),
 changed_at TIMESTAMPTZ NOT NULL,
 source_id UUID REFERENCES integration_sources(id),
 source_event_id TEXT,
 reason_code TEXT,
 quality_code TEXT NOT NULL DEFAULT 'unknown',
 is_synthetic BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE INDEX equipment_state_time_idx ON equipment_state_events(equipment_id,changed_at DESC);

CREATE TABLE line_performance_observations (
 id BIGSERIAL PRIMARY KEY,
 line_id UUID NOT NULL REFERENCES production_lines(id),
 observed_at TIMESTAMPTZ NOT NULL,
 planned_output NUMERIC,
 actual_output NUMERIC,
 output_unit TEXT,
 availability_pct NUMERIC CHECK(availability_pct BETWEEN 0 AND 100),
 performance_pct NUMERIC CHECK(performance_pct BETWEEN 0 AND 100),
 quality_pct NUMERIC CHECK(quality_pct BETWEEN 0 AND 100),
 source_id UUID REFERENCES integration_sources(id),
 quality_code TEXT NOT NULL DEFAULT 'unknown',
 is_synthetic BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE INDEX line_performance_time_idx ON line_performance_observations(line_id,observed_at DESC);

CREATE TABLE alarm_acknowledgements (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 alarm_id UUID NOT NULL REFERENCES alarm_events(id),
 actor_identity TEXT NOT NULL,
 acknowledged_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 comment TEXT
);

CREATE TABLE dashboard_configurations (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 site_id UUID REFERENCES sites(id),
 config_key TEXT NOT NULL,
 config_value JSONB NOT NULL,
 version_no INTEGER NOT NULL DEFAULT 1,
 updated_by TEXT NOT NULL,
 updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 UNIQUE(site_id,config_key)
);

-- Important: production implementations should add tenant/site authorization
-- policies, retention rules, partitioning, immutable audit protections and
-- controlled migration execution appropriate to the deployment environment.
