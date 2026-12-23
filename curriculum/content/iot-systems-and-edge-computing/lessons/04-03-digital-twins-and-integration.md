---
title: Digital twins and integration
module: 4
position: 3
minutes: 30
objectives:
  - Explain digital twins and their levels
  - Integrate IoT data with business systems
  - Use events and APIs
skills: [iot-architecture-connectivity, edge-data-processing]
sources:
  - title: "Digital Twin Consortium: definition of a digital twin"
    url: https://www.digitaltwinconsortium.org/
  - title: "Eclipse Ditto documentation"
    url: https://eclipse.dev/ditto/
  - title: "Wikipedia: Digital twin"
    url: https://en.wikipedia.org/wiki/Digital_twin
---

## Why this matters

IoT value appears when device data changes business decisions: a maintenance work order created automatically, a shipment rerouted, an invoice based on metered usage, a production line optimised. **Digital twins** organise device data around the real-world things it describes, and **integration** connects it to ERP, maintenance, CRM and analytics systems.

## What a digital twin is

A **digital twin** is a digital representation of a real asset, process or system, kept in sync with it through data, used to understand, predict and optimise. Levels of sophistication:

| Level | What it does | Example |
|---|---|---|
| Descriptive | Current state and history of an asset with its context | Pump P-12: status, pressure, hours run, maintenance history, documents |
| Diagnostic | Explains why something happens | Rising vibration correlated with bearing wear |
| Predictive | Forecasts future state | Remaining useful life of the bearing: ~40 days |
| Prescriptive / simulation | Tests "what if" and recommends actions | Simulate reducing speed to extend life until the planned shutdown |

The key idea is **modelling assets, not devices**: a pump has several sensors, sensors get replaced, but the pump's twin keeps its history. Models describe asset types, properties, relationships (site → line → machine → component) and telemetry. Standards and tools include DTDL (Azure Digital Twins), Eclipse Ditto, Asset Administration Shell (Industry 4.0), and building models like Brick and Haystack.

## Integration patterns

- **Events to business systems**: alarms and state changes become events (on a message broker or event bus like Kafka) consumed by maintenance (CMMS), ERP, ticketing or notification services.
- **APIs**: twins and data exposed via REST/GraphQL for apps and partners.
- **Batch and analytics**: data exported to data warehouses and lakes for reporting and ML.
- **Commands from business systems**: for example a utility's billing system triggering a meter read, with authorisation and audit.

An event linking IoT to maintenance, with an idempotency key so retries don't create duplicate work orders:

```python
import hashlib, json
from datetime import datetime, timezone

def make_work_order_event(asset, alarm, detected_at):
    key = hashlib.sha256(f"{asset['id']}|{alarm['code']}|{detected_at[:13]}".encode()).hexdigest()[:16]   # one per asset/alarm/hour
    return {
        "type": "maintenance.work_order.requested", "idempotency_key": key,
        "asset_id": asset["id"], "asset_name": asset["name"], "site": asset["site"],
        "problem": alarm["text"], "priority": "high" if alarm["severity"] >= 3 else "normal",
        "evidence": alarm["evidence"], "detected_at": detected_at,
    }

asset = {"id": "PUMP-12", "name": "Cooling water pump 12", "site": "Kazan plant 2"}
alarm = {"code": "VIB_BEARING", "text": "Bearing vibration above baseline for 30 min", "severity": 3,
         "evidence": {"rms_mm_s": 7.4, "baseline_mm_s": 2.8, "iso_10816_zone": "C"}}
e1 = make_work_order_event(asset, alarm, "2026-12-23T09:42:00Z")
e2 = make_work_order_event(asset, alarm, "2026-12-23T09:47:00Z")      # the same alarm re-sent 5 minutes later
print(json.dumps(e1, indent=2))
print("duplicate detected by consumer:", e1["idempotency_key"] == e2["idempotency_key"])
```

```text
{
  "type": "maintenance.work_order.requested",
  "idempotency_key": "3cf97a84ac1d92c2",
  "asset_id": "PUMP-12",
  "asset_name": "Cooling water pump 12",
  "site": "Kazan plant 2",
  "problem": "Bearing vibration above baseline for 30 min",
  "priority": "high",
  "evidence": {
    "rms_mm_s": 7.4,
    "baseline_mm_s": 2.8,
    "iso_10816_zone": "C"
  },
  "detected_at": "2026-12-23T09:42:00Z"
}
duplicate detected by consumer: True
```

## Integration concerns

- **Identity mapping**: device IDs ↔ asset IDs ↔ ERP equipment numbers; keep a single source of truth.
- **Semantics**: units, naming and meaning consistent across systems.
- **Reliability**: at-least-once delivery with idempotent consumers; dead-letter queues for failures.
- **Security**: least-privilege access between IoT and business systems, especially for commands.
- **Ownership**: who acts on an event, and what happens if nobody does?

## Common mistakes

- **Twins of devices** instead of assets, losing history when sensors are replaced.
- **Dashboards without integration**, so alarms don't reach the people who fix things.
- **Duplicate work orders** from retried events.
- **"Digital twin" marketing** for what is really just a 3D model without live data.
- **Unmapped identifiers** between IoT and ERP.

## Try it

A fleet of 300 delivery refrigerated trucks has temperature sensors. Which events and integrations would you create?

Possible answer: twins per truck (and per trailer compartment) with current temperature, location, door state and shipment ID; events: temperature excursion (to dispatch and the customer portal), door open too long (to the driver app), sensor offline (to fleet maintenance), shipment completed with temperature summary (to ERP and customer for compliance records); integrate with the TMS (transport management) for shipment IDs and with the CMMS for refrigeration unit maintenance; idempotent consumers and audit trails.

## Summary

- A digital twin represents a real asset, synced with data, from descriptive to predictive and prescriptive levels; model assets and their relationships, not just devices.
- Integrate via events, APIs and batch exports; IoT value comes from actions in business systems.
- Handle identity mapping, semantics, reliable idempotent delivery, security and ownership.

## Key terms

- **Digital twin:** A live digital representation of a real asset or system.
- **Asset model:** The structure of asset types, properties and relationships.
- **CMMS:** Computerised maintenance management system.
- **Idempotency key:** A key letting consumers ignore duplicates.
- **Dead-letter queue:** Where failed messages go for investigation.
