# OT Read-only Integration Standard

## Reference flow

```text
PLC / DCS / SCADA / BMS / EMS / Historian / Meter
                    |
          Site-owned interface
                    |
       Industrial DMZ / approved gateway
                    |
        Read-only integration worker
                    |
    Queue / staging / validation / normalization
                    |
       Orbita API + application database
                    |
         Role-scoped web dashboards
```

The exact topology is approved by the customer's OT security and automation owners. A diagram is not authorization to connect.

## Approved acquisition order

1. Prefer a site-supported historian API or reporting replica.
2. Otherwise use a site-approved gateway configured for read-only access.
3. For offline trials, use an approved, sanitized export with documented timestamps and units.
4. Direct controller connections require a separate site risk assessment and explicit authorization; they are not the default design.

## Connector behavior

Every connector must:
- Have a unique source ID and site owner.
- Use an allowlisted endpoint and a dedicated least-privilege identity.
- Read only the agreed point list.
- Preserve source timestamp, receive timestamp, source quality and sequence/version metadata when available.
- Normalize units without discarding the original engineering unit and raw value.
- Mark stale, missing, uncertain and bad-quality observations explicitly.
- Buffer safely during temporary application outages and apply bounded retry/backoff.
- Reject malformed or out-of-range payloads into a quarantine/error path rather than silently coercing values.
- Emit integration health and latency metrics.
- Never send commands, recipes, setpoints, acknowledgements or writes to OT equipment.

## Data quality states

| State | Meaning | Dashboard behavior |
|---|---|---|
| good | Source reports valid value and mapping is current | Display with timestamp |
| uncertain | Source quality is uncertain or mapping needs review | Show visible quality warning |
| bad | Source explicitly reports bad quality | Do not present as current trusted value |
| stale | No update within configured freshness window | Mark stale; show last observation time |
| missing | Expected observation absent | Show data gap |
| unknown | Quality semantics not yet mapped | Label as unknown; do not infer good |

Freshness windows are configured per signal class and approved by the source owner. Do not use one global timeout for every instrument.

## Commissioning sequence

- Agree intended use, site scope, point list and data owner.
- Review network zones, firewall allowlist, identity and certificate requirements.
- Test against a non-production source or sanitized export.
- Reconcile representative readings with the authoritative source.
- Test clock offsets, daylight-saving handling, duplicate messages, out-of-order messages and source interruption.
- Confirm recovery, buffering, alerting and audit behavior.
- Obtain Operations, Automation, IT/OT and Quality sign-off appropriate to intended use.

## Prohibited assumptions

- A green icon does not establish a validated environmental condition.
- A dashboard alarm is not automatically a qualified GMP alarm.
- A source connection does not confer authority to change the source.
- A data point without units, provenance or timestamp is not production-ready.
- A successful demo import does not demonstrate production network security.
