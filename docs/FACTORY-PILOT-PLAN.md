# Factory Discovery & Pilot Plan — Orbita Pharma

**Document status:** Proposal template for discussion. Durations and scope are indicative and must be agreed with the factory.

## 1. Pilot objective

Demonstrate whether a read-only Orbita operations layer can reliably consolidate selected production, equipment, environmental and utility information from one agreed manufacturing area, while preserving existing system ownership and OT security boundaries.

The pilot is not a production-control project, validated EMS replacement, MES replacement, QMS replacement or batch-release tool.

## 2. Recommended first-pilot scope

Choose one area with an engaged process owner and accessible read-only data. A sensible starting scope is one packaging or solid-dose line plus a small set of associated equipment and utility points. If the factory's priority is environmental visibility, choose one defined suite and its associated HVAC/EMS signals instead.

### Included
- One site, one pilot area, agreed assets and signals.
- Source-system and tag inventory.
- Read-only data acquisition through a site-approved gateway or historian API.
- Timestamp normalization, units, source identity and quality/freshness flags.
- Executive / area dashboard and equipment drill-down.
- Basic event and downtime context where an authoritative source exists.
- Data reconciliation, user review and handover documentation.

### Excluded from initial pilot
- PLC/SCADA write access, remote control or setpoint changes.
- Replacement of validated MES, EMS, BMS, LIMS, QMS or ERP.
- Electronic batch record creation or approval.
- Product disposition, batch release or quality decisions.
- AI-based autonomous decisions.
- Any GxP intended use before formal assessment and validation planning.

## 3. Work packages and indicative sequence

| Work package | Main activities | Exit evidence |
|---|---|---|
| A. Discovery | Stakeholder interviews, process walkthrough, current-system inventory, intended-use definition | Signed scope and requirements register |
| B. Architecture & security | OT/IT zoning, approved data path, identity model, data classification, retention and threat review | Approved architecture and security actions |
| C. Data mapping | Tag list, source identifiers, units, sampling, timestamp semantics, quality codes | Reviewed tag-mapping workbook |
| D. Integration build | Read-only connector, buffering, normalization, monitoring and error handling | Connector test evidence |
| E. Application configuration | Site/area/assets, roles, dashboards, events, KPI definitions | Configured pilot environment |
| F. Verification & handover | Reconciliation, functional tests, user acceptance, backup/restore and support training | Test report, issue log and handover pack |

A typical small pilot may take several weeks after access, source documentation and approvals are available. The schedule must be estimated after discovery; network approvals, vendor access, source quality and validation requirements can materially change it.

## 4. Factory inputs required

### People
- Executive sponsor.
- Production / operations owner.
- Engineering and automation owner.
- IT infrastructure and cybersecurity representative.
- Quality Assurance / CSV representative.
- Maintenance and utilities representatives.
- MES / historian / BMS / EMS system owners as applicable.

### Technical information
- Current network and zone diagrams.
- SCADA/DCS/BMS/EMS/historian inventory and versions.
- Read-only interface documentation and approved access method.
- Tag list with descriptions, data types, units and scan/update rates.
- Asset hierarchy and equipment identifiers.
- Alarm/event source and lifecycle semantics.
- Time synchronization approach and source timezone.
- Data retention and backup requirements.

### Governance information
- Intended use and prohibited use.
- Data owner and authoritative system for each data category.
- Site-approved alarm and escalation procedures.
- Applicable GxP assessment and validation policy.
- Access, audit, retention and change-control requirements.

## 5. Acceptance criteria

Acceptance criteria are agreed before build. Suggested measurable checks:

1. All pilot signals have an owner, source identifier, unit, expected update interval and mapping record.
2. Data is acquired through the approved read-only path; no write/control function is exposed.
3. Displayed values can be reconciled to source-system values within a tolerance agreed per signal.
4. Source timestamp, ingestion timestamp, quality state and stale-data state are visible.
5. Loss of source communication is clearly represented and does not silently display old values as current.
6. User roles restrict access to the agreed site and functions.
7. Events and KPI calculations have documented definitions and traceable source references.
8. Functional tests and unresolved defects are recorded; critical defects are closed or explicitly accepted by the sponsor.
9. Backup/restore and support ownership are demonstrated or documented.
10. Operations, Engineering, IT/OT and Quality review the pilot outcome within their responsibilities.

## 6. OT security design requirements

- Separate OT, industrial DMZ and enterprise application zones.
- Use only site-approved read-only identities and endpoints.
- No direct browser-to-PLC communication and no inbound internet path to control systems.
- Prefer an established historian/API or approved gateway over direct controller access.
- Restrict network flows to documented allowlists.
- Log access and integration health; synchronize time.
- Define patching, secrets, certificates, vulnerability response and backup ownership.
- Perform customer security review before connection.
- Do not use production credentials or real plant data in a public demo.

## 7. GxP / data integrity decision gate

Quality and CSV determine intended use, system classification, applicable regulations/guidance, validation scope and records requirements. If Orbita is used only for non-GxP operational awareness, document that boundary. If a GxP-relevant use is proposed, stop and establish requirements, supplier assessment, risk assessment, validation plan, traceability, test evidence, audit-trail review, change control and operational procedures before that use begins.

The prototype itself is not validated. UI labels, login concepts or an audit table do not establish compliance.

## 8. Pilot outcome report

The final pilot report should contain:
- Approved scope and deviations from scope.
- Source inventory and integration topology.
- Data quality and reconciliation results.
- Functional test and user acceptance results.
- Security findings and remediation status.
- KPI definitions and calculation evidence.
- Benefits measured against a customer-provided baseline.
- Open risks, exclusions and support model.
- Recommendation from the joint project team on whether to stop, remediate or scale.

## 9. Commercial proposal inputs

Do not quote a fixed price before discovery. Estimate separately:
- Discovery and solution design.
- Integration engineering per source/system.
- Application configuration and dashboards.
- Infrastructure / hosting / database / backup.
- Security assessment and customer network work.
- Validation and CSV support if required.
- Training, warranty, support and ongoing maintenance.

Customer-specific software licenses, vendor services, instrumentation, network hardware and validation effort must be identified as separate assumptions.
