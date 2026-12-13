# ORBITA PHARMA — Data Dictionary & KPI Definitions

## Status
Draft design reference for a concept prototype. No KPI is approved for operational, financial, regulatory or batch-disposition use until definitions are agreed by the customer.

## Core entities
- Site: physical manufacturing location and time-zone context.
- Production area: domain such as solid dose, liquids, sterile injectables or utilities.
- Production line: production asset group within an area.
- Equipment: maintainable/monitorable asset with a stable customer asset identifier.
- Tag definition: approved mapping from a source-system signal to an Orbita canonical key.
- Telemetry observation: timestamped source observation plus ingestion timestamp and quality code.
- Alarm event: event raised by a source system; its severity and lifecycle remain traceable to that source.
- Downtime event: interval associated with an equipment or line and a controlled reason code.
- Batch reference: pointer to an authoritative batch record in the customer's source system; not a duplicate batch record.
- Quality event reference: pointer to an authoritative deviation/OOS/CAPA or other quality record.
- Environmental observation: measurement or status from an approved monitoring source.
- Utility observation: timestamped meter or utility-system observation.

## Candidate KPI definitions (require customer approval)
### Availability
Candidate formula: Operating Time / Planned Production Time × 100.
The business must define planned production time, planned stops, excluded periods, shift boundaries and treatment of unknown states.

### Performance
Candidate formula: (Ideal Cycle Time × Total Count) / Operating Time × 100.
Requires approved ideal cycle-time master data and consistent count semantics. Do not compare unlike products or pack formats without normalization.

### Quality rate
Candidate formula: Good Count / Total Count × 100.
The authoritative meaning of "good" and "total" must come from approved production/quality records. Orbita must not infer batch disposition.

### OEE
Candidate formula: Availability × Performance × Quality.
Only display when all three component definitions and source data are approved for the selected process. OEE is not automatically suitable for every pharmaceutical process or batch context.

### Downtime
Candidate duration: end timestamp − start timestamp.
Reason codes, planned/unplanned classification, ownership and whether events overlap must be defined by the site.

### Output attainment
Candidate formula: Actual accepted output / Planned output × 100.
Units, product/pack context, rework, rejected quantities and batch boundaries must be defined.

## Data quality states
Recommended canonical states: good, uncertain, bad, stale, missing, substituted, unknown.
Never silently convert bad, stale or missing source data to zero or a normal status. Show freshness and source quality in detail views.

## Pharmaceutical-specific cautions
- Batch execution and release decisions remain with approved MES/QMS/ERP workflows and authorized personnel.
- Environmental monitoring and cleanroom status must be sourced from qualified/validated systems and interpreted under site procedures.
- A dashboard alarm is an operational notification, not automatically a GMP deviation.
- The prototype must not store patient-identifiable data or real batch data.
- Any GxP intended use requires Quality/CSV assessment, validation, access controls, audit trail controls, retention and change control.
