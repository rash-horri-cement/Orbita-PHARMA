# SCADA / Historian Tag Mapping Blueprint

## Purpose
Define a controlled, read-only mapping from approved site data sources into Orbita's canonical monitoring model. The entries below are illustrative tag names only; they are not actual plant addresses or validated alarm limits.

## Integration boundary
PLC / DCS → SCADA → site historian or industrial DMZ gateway → integration service → Orbita API → dashboard.

- Do not connect a browser directly to PLCs or SCADA.
- Do not expose control/write endpoints to Orbita.
- Use customer-approved, segmented network paths and allowlisted source endpoints.
- Keep production control and safety functions independent of this application.
- Confirm protocol, source ownership, sampling rate, time synchronization and data-quality semantics with site OT/Automation.

## Canonical tag record
| Field | Meaning |
|---|---|
| site_code | Site identifier |
| source_system | Historian / SCADA / BMS / EMS source |
| source_path | Exact approved source address |
| canonical_tag | Stable Orbita tag key |
| asset_code | Equipment or area identifier |
| value_type | Numeric, Boolean, or text |
| engineering_unit | °C, %, kPa, kW, count/min, etc. |
| sample_interval | Approved acquisition interval |
| quality_mapping | Source quality to Orbita quality |
| criticality | Informational classification, not a process limit |
| owner | OT / Engineering / Quality data owner |
| approval_ref | Change-control or mapping approval reference |

## Example mapping catalogue (synthetic)
| Domain | Asset | Canonical tag | Illustrative unit | Intended display |
|---|---|---|---|---|
| Solid dose | Tablet press | SOL.PRESS.STATE | enum | Equipment state |
| Solid dose | Tablet press | SOL.PRESS.SPEED | count/min | Production trend |
| Solid dose | Coating unit | SOL.COAT.STATE | enum | Equipment state |
| Liquids | Preparation vessel | LIQ.VESSEL.STATE | enum | Equipment state |
| Liquids | Mixing system | LIQ.MIXER.STATE | enum | Equipment state |
| Liquids | Filling line | LIQ.FILLER.COUNT | count | Output trend |
| Sterile | Aseptic suite | STR.SUITE.ENV.STATUS | enum | Environment status reference |
| Sterile | Filling line | STR.FILL.STATE | enum | Equipment state |
| Utilities | Electrical meter | UTIL.POWER.ACTIVE | kW | Energy dashboard |
| Utilities | HVAC monitor | UTIL.HVAC.STATUS | enum | Utility status |

## Data acquisition rules
1. Preserve source timestamp and ingestion timestamp separately.
2. Preserve source quality/status codes; never convert bad-quality data into a normal value.
3. Store engineering units and source identity with each mapped tag.
4. Define deadband, polling/subscription interval and retention with OT data owners.
5. Handle stale, missing, out-of-order and duplicate observations explicitly.
6. Maintain a versioned mapping catalogue and approval trail.
7. Mark prototype fixtures as synthetic and keep them separate from live observations.

## Sterile manufacturing note
Environmental monitoring values and alarms must be interpreted under the site's approved procedures and validated systems. Orbita may provide a visibility layer; it must not replace the site's qualified environmental monitoring system or Quality decisions.

## Commissioning checklist
- Source and tag ownership confirmed.
- Read-only path approved by OT cybersecurity.
- Network segmentation and firewall rules reviewed.
- Tag units, ranges, quality flags and timestamps verified.
- Sampling and retention agreed.
- Reconciliation against source historian completed.
- Quality / CSV impact assessment completed where applicable.
- Change control and rollback plan approved.
