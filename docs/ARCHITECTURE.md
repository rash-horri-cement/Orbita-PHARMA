# Initial System Architecture

## Product intent
A group-level operations intelligence and monitoring layer for sites manufacturing solid-dose, liquid and sterile injectable products.

## Logical layers
1. OT sources: PLC, DCS, SCADA, BMS, EMS, equipment controllers and utility meters.
2. Industrial data layer: site-approved historian and/or read-only gateway.
3. Integration services: protocol adapters, tag mapping, timestamp normalization, quality flags, buffering and API publishing.
4. Application services: site/line/equipment registry, alarms, downtime, batch references, quality-event references, user/role administration and reporting.
5. Storage: PostgreSQL for relational application data; historian/time-series storage for high-volume telemetry.
6. Presentation: executive, production, engineering, quality and utilities views.

## Data flow
OT source → segmented industrial DMZ / approved gateway → integration service → historian or time-series store → application API → web dashboard.

The dashboard consumes approved data and must not issue control commands to PLC/SCADA.

## Manufacturing domains
- Solid dose: dispensing, granulation, drying, blending, compression, coating and packaging.
- Liquids: preparation, mixing, transfer, filling, capping and packaging.
- Sterile injectables: component preparation, washing, sterilization, aseptic filling, stoppering/sealing and inspection. Exact stages are site- and product-specific.

## System boundary
Orbita is not a replacement for validated MES, QMS, LIMS, EMS, BMS, SCADA or ERP. Authoritative records remain in their validated source systems unless a formal system-of-record decision is approved.

## Deployment path
Prototype: static browser application with synthetic data.
Future: customer-approved on-premises/private infrastructure, hardened API, managed database, monitored integration services, backup/restore and controlled releases.

## Expanded operational domains
- Environmental zones: site-defined room metadata, temperature, humidity, differential pressure and particle-monitoring references where available.
- HVAC assets: AHU status, source freshness and equipment-health context.
- Utilities: meter registry and interval/cumulative readings for electricity, purified water, steam, compressed air and chilled water.
- Data quality: source identity, source point, observation and ingestion timestamps, quality state, calibration reference and synthetic-data flag.

## Integration and governance constraints
Environmental limits and room classifications are site-controlled configuration, not universal constants. Threshold configuration requires documented ownership, approval and effective dates. Dashboard alarm states are informational and do not replace validated EMS/BMS alarms, approved response procedures or Quality decisions. Utility intensity metrics require reconciled meter boundaries and production context.

Migration 003_environment_utilities.sql adds the environmental-zone/configuration and utility-meter data model. It has not been executed against a customer database; schema review, migration-order testing and qualification are still required.
