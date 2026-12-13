# International Benchmark — Pharmaceutical Plant Monitoring

**Purpose:** Document public examples that inform Orbita Pharma's product scope. This is a design benchmark, not a market-share study, vendor endorsement, or claim that Orbita duplicates a validated commercial platform. Reviewed 14 December 2026.

## Executive finding

Comparable capabilities are deployed internationally. They are commonly delivered as an ecosystem of MES, SCADA/DCS, historian, BMS/EMS, maintenance and analytics systems, with an operations-intelligence layer consolidating selected information. Orbita should therefore be positioned as a read-only operational visibility and analytics layer that complements authoritative systems rather than replacing them.

## Publicly documented examples

| Organization / solution | Publicly described capability | Design implication for Orbita |
|---|---|---|
| Pfizer Freiburg / Siemens | Continuous pharmaceutical production; MES connects process control and electronic batch records; SIMATIC IT and WinCC used in the automation architecture. | Separate operational visualization from validated manufacturing execution and batch records. |
| AGC Pharma Chemicals / Siemens | SIMATIC PCS 7 and Opcenter Execution Pharma; control data can feed electronic manufacturing guides. | Provide traceable integration references to MES rather than recreating batch execution. |
| Senju Pharmaceutical / Yokogawa OpreX EMS | Environmental monitoring for temperature, humidity, cleanroom differential pressure and equipment data; trend visualization and maintenance benefits. | Dedicated environmental page with time series, source quality and event context. |
| Develco Pharma / Siemens Desigo CC | Integrated facility/laboratory monitoring including room conditions and building systems. | Treat BMS/HVAC as a first-class operational domain. |
| Boehringer Ingelheim / ifm | Condition monitoring of ventilation systems serving pharmaceutical production rooms, with a dashboard for preventive maintenance. | Connect asset health and maintenance context to AHU views. |
| Körber PAS-X | Life-sciences MES, digital manufacturing workflows, integration with enterprise and shop-floor systems, analytics and multi-site scale. | Keep MES integration as a reference/handshake, not a replacement for validated MES. |
| Infosys Pharma Manufacturing Insights | Combines MES, DCS, ERP and manufacturing applications; process-order and batch visibility, equipment context and KPI dashboards. | Model site → area → line → equipment → process/batch reference relationships. |
| Eupry environmental operating system | Temperature, RH, differential pressure and particles; calibration/validation records and connections to GxP, IT and OT systems. | Environmental monitoring needs calibration status, auditability, alarm routing and validated boundaries. |
| Honeywell TrackWise Manufacturing | Modular combination of manufacturing operations, process visualization and historian functions. | Offer modular deployment and clear system-of-record boundaries. |

## Sources

1. Siemens — Pfizer digital pharmaceutical production: https://www.siemens.com/en-us/company/insights/pharmaceutical-production-4-0/
2. Siemens — Smart manufacturing for pharmaceuticals / AGC Pharma Chemicals: https://www.siemens.com/en-us/digital-thread/smart-manufacturing/pharmaceuticals/
3. Yokogawa — Senju Pharmaceutical environmental monitoring reference: https://www.yokogawa.com/library/resources/references/successstory-senju-pharmaceutical-en/
4. Siemens — Develco Pharma Desigo CC reference: https://references.siemens.com/en/reference/develco-pharma-gmbh
5. ifm — Boehringer Ingelheim condition monitoring reference: https://www.ifm.com/ca/en/shared/successstories/reports/boehringer-ingelheim
6. Körber — PAS-X life sciences MES: https://www.koerber.com/en/solutions/software-and-ai/life-sciences-mes
7. Infosys — Pharma Manufacturing Insights: https://www.infosys.com/services/engineering-services/service-offerings/pharma-manufacturing-insights.html
8. Eupry — Environmental monitoring for pharma manufacturing: https://eupry.com/sales/pharma-manufacturing
9. Honeywell — TrackWise Manufacturing: https://www.honeywell.com/us/en/process-automation-technology/solutions/trackwise/trackwise-manufacturing-pharma-mes

## Product direction derived from the benchmark

### Core experience
- Holding portfolio and site comparison.
- Executive operations overview.
- Production areas: solid dose, liquids, sterile injectables.
- Equipment register, state, downtime and event drill-down.
- Environmental monitoring and HVAC / cleanroom overview.
- Utilities and energy monitoring.
- Reports, KPI dictionary and management action tracking.

### Integration boundaries
- PLC/DCS/SCADA/BMS/EMS and meters are sources; Orbita does not control them.
- MES, QMS, LIMS and ERP remain authoritative for their governed records.
- Batch references and quality-event references are read-only context unless a formal system-of-record and validation decision is made.
- Data freshness, source quality, timestamp provenance and synthetic/real data flags must be visible.

### What this benchmark does not establish
- It does not prove that Orbita is equivalent to Siemens, Körber, Yokogawa, Honeywell or any other vendor.
- It does not validate Orbita or establish regulatory compliance.
- Public case studies are selected examples and are not an exhaustive survey of the market.
