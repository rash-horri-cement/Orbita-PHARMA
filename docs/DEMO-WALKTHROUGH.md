# Orbita Pharma — Demonstration Walkthrough

**Audience:** Factory management, production, engineering, IT/OT and Quality stakeholders.  
**Suggested duration:** 8–12 minutes.  
**Environment:** Prototype screens with synthetic data only.

## Opening (1 minute)

"Orbita Pharma is a proposed operational intelligence layer. It does not replace the plant's existing control, MES or quality systems. Its purpose is to give authorized teams a consolidated view of selected operational information while preserving the original systems as the authoritative sources."

Point out the DEMO DATA label before showing any KPIs.

## 1. Executive overview (1 minute)

Open the main dashboard:
- Explain the high-level KPIs as sample placeholders.
- Show line status and prioritized events.
- Explain that the production manager can move from group-level status into an operational domain.

Do not present the sample percentages as customer results.

## 2. Production and equipment (2 minutes)

Open Plant Monitor and one manufacturing domain:
- Show the hierarchy of manufacturing area, line and equipment.
- Open an equipment detail.
- Explain how status, downtime and events would be populated from approved SCADA/historian sources.
- Explain that Orbita is read-only and does not send commands to equipment.

## 3. Environment & HVAC (1 minute)

Open Environment & HVAC:
- Show zones, HVAC assets and parameter trends.
- Explain that room classification, limits and escalation rules are site-specific.
- Show how stale data is distinguished from a healthy reporting source.
- State clearly that validated EMS/BMS and approved procedures remain authoritative.

## 4. Utilities & energy (1 minute)

Open Utilities & Energy:
- Show the meter register and source-health indicators.
- Explain the difference between cumulative meter totals, interval consumption and instantaneous rates.
- Describe energy-per-batch or water-per-unit as candidate KPIs that require reconciled meter boundaries and production context.

## 5. Reports and holding view (1 minute)

Open Reports & Analytics and Holding Overview:
- Explain consistent KPI definitions across sites.
- Show how management can compare sites only after agreeing common definitions, units, boundaries and data-quality criteria.
- Emphasize that the current sample sites and values are illustrative.

## 6. Close with the pilot request (2 minutes)

Ask the factory to nominate:
- An executive sponsor.
- Production and Engineering owners.
- IT/OT and cybersecurity contacts.
- Quality/CSV contact.
- One pilot area and the relevant system owners.

Propose a discovery phase to confirm source availability, network boundaries, data quality, intended use and acceptance criteria before any production connection.

## Questions to invite

1. Which operational decision should this platform help improve first?
2. Which system is authoritative for line state, environmental status, utility consumption and downtime?
3. Which read-only interfaces are approved and available?
4. Which KPIs are already defined by the factory, and who owns them?
5. What restrictions apply to data hosting, remote access and retention?
6. Does any proposed use fall within the site's GxP scope?

## Do not claim

- Do not say that the demo is connected to a live PLC, SCADA, MES, EMS or BMS.
- Do not say that the application is validated, GMP-compliant or Part 11 compliant.
- Do not claim guaranteed savings, improved batch release or quantified ROI without customer baseline evidence.
- Do not imply that dashboard alarms replace approved site alarm response or Quality review.

## Pre-meeting checklist

- [ ] Open the executive overview and confirm all navigation links.
- [ ] Open each of the three manufacturing-domain pages.
- [ ] Open Plant Monitor and one equipment detail.
- [ ] Open Environment & HVAC.
- [ ] Open Utilities & Energy.
- [ ] Open Reports & Analytics and Holding Overview.
- [ ] Open this Presentation Center.
- [ ] Confirm every sample value is labeled as synthetic/demo.
- [ ] Prepare a one-page list of discovery questions and pilot assumptions.
