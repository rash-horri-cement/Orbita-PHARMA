-- ORBITA PHARMA — Migration 003
-- Environmental zones, configurable parameter governance and utility meter registry.
-- Review, threat-model and validate before any production deployment.
-- Thresholds below are configuration records only; no GMP limits are pre-populated.

CREATE TABLE environmental_zones (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 site_id UUID NOT NULL REFERENCES sites(id),
 zone_code TEXT NOT NULL,
 zone_name TEXT NOT NULL,
 room_classification TEXT,
 area_code TEXT,
 active BOOLEAN NOT NULL DEFAULT TRUE,
 source_system TEXT,
 source_zone_id TEXT,
 UNIQUE(site_id, zone_code)
);

CREATE TABLE environmental_parameter_configs (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 zone_id UUID NOT NULL REFERENCES environmental_zones(id),
 parameter_code TEXT NOT NULL,
 engineering_unit TEXT NOT NULL,
 lower_limit NUMERIC,
 upper_limit NUMERIC,
 effective_from TIMESTAMPTZ NOT NULL,
 effective_to TIMESTAMPTZ,
 approval_reference TEXT,
 approved_by TEXT,
 approved_at TIMESTAMPTZ,
 config_status TEXT NOT NULL DEFAULT 'draft'
   CHECK(config_status IN ('draft','approved','retired')),
 CHECK(lower_limit IS NULL OR upper_limit IS NULL OR lower_limit <= upper_limit),
 CHECK(effective_to IS NULL OR effective_to > effective_from)
);
CREATE INDEX env_config_zone_parameter_idx
 ON environmental_parameter_configs(zone_id, parameter_code, effective_from DESC);

CREATE TABLE environmental_measurements (
 id BIGSERIAL PRIMARY KEY,
 zone_id UUID NOT NULL REFERENCES environmental_zones(id),
 parameter_code TEXT NOT NULL,
 numeric_value NUMERIC,
 text_value TEXT,
 engineering_unit TEXT NOT NULL,
 observed_at TIMESTAMPTZ NOT NULL,
 ingested_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 source_system TEXT NOT NULL,
 source_point_id TEXT,
 quality_code TEXT NOT NULL DEFAULT 'unknown',
 calibration_reference TEXT,
 is_synthetic BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE INDEX env_measurements_zone_time_idx
 ON environmental_measurements(zone_id, parameter_code, observed_at DESC);

CREATE TABLE utility_meters (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 site_id UUID NOT NULL REFERENCES sites(id),
 meter_code TEXT NOT NULL,
 utility_type TEXT NOT NULL,
 meter_name TEXT NOT NULL,
 area_code TEXT,
 engineering_unit TEXT NOT NULL,
 source_system TEXT,
 source_point_id TEXT,
 active BOOLEAN NOT NULL DEFAULT TRUE,
 UNIQUE(site_id, meter_code)
);

CREATE TABLE utility_meter_readings (
 id BIGSERIAL PRIMARY KEY,
 meter_id UUID NOT NULL REFERENCES utility_meters(id),
 reading_value NUMERIC NOT NULL,
 reading_kind TEXT NOT NULL DEFAULT 'interval_consumption'
   CHECK(reading_kind IN ('cumulative_total','interval_consumption','instantaneous_rate')),
 observed_at TIMESTAMPTZ NOT NULL,
 ingested_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 quality_code TEXT NOT NULL DEFAULT 'unknown',
 source_sequence TEXT,
 is_synthetic BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE INDEX utility_meter_readings_time_idx
 ON utility_meter_readings(meter_id, observed_at DESC);

CREATE TABLE data_source_health (
 id BIGSERIAL PRIMARY KEY,
 site_id UUID NOT NULL REFERENCES sites(id),
 source_system TEXT NOT NULL,
 source_endpoint_code TEXT,
 health_state TEXT NOT NULL
   CHECK(health_state IN ('healthy','degraded','stale','unavailable','unknown')),
 last_success_at TIMESTAMPTZ,
 checked_at TIMESTAMPTZ NOT NULL DEFAULT now(),
 details TEXT,
 is_synthetic BOOLEAN NOT NULL DEFAULT FALSE
);
CREATE INDEX data_source_health_site_time_idx
 ON data_source_health(site_id, checked_at DESC);

-- Operational note:
-- Do not infer validated environmental status from dashboard color alone.
-- Site-approved procedures, validated source systems, alarm qualification,
-- calibration and Quality oversight remain authoritative.
