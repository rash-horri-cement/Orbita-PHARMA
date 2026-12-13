# Security, Data Integrity and GxP Design Principles

This is a design baseline, not a compliance claim.

## Security
- Separate enterprise IT, industrial OT and industrial DMZ zones.
- No direct inbound internet access to PLCs or SCADA.
- Read-only integration identities by default; least privilege and allowlisted endpoints.
- MFA for privileged and remote access where supported.
- Role-based access control and separation of duties.
- TLS in transit and encryption at rest where supported.
- Protected security logs, time synchronization and monitored access.
- Tested backup, restore and disaster-recovery procedures.
- Secure development, dependency review, vulnerability management and controlled releases.

## Data integrity
For GxP-relevant information, define intended use and authoritative source. Preserve source timestamps, ingestion timestamps, source identity, units, quality/status flags and lineage. Never silently overwrite source observations. Corrections must be traceable.

## Audit trail
A production implementation must define who did what, when, why, and before/after values where applicable. Audit trails must be protected and reviewed under approved procedures.

## Validation
Applicability of EU GMP Annex 11, 21 CFR Part 11 and relevant data-integrity guidance must be assessed by the customer's Quality/CSV and regulatory teams. Validation scope depends on intended use and system classification. A prototype is not validated merely because it has login screens or audit tables.

## Prototype restrictions
- No equipment control or setpoint writes.
- No product disposition or batch-release decisions.
- No automated quality approval.
- No claims of GMP/Part 11 compliance.
- No real patient, product, batch or employee data in demo fixtures.
