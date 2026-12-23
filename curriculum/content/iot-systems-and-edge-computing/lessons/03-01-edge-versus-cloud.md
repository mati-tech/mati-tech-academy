---
title: Edge versus cloud
module: 3
position: 1
minutes: 30
objectives:
  - Decide what runs at the edge
  - Design gateways
  - Handle offline operation
skills: [edge-data-processing]
sources:
  - title: "Eclipse Foundation: edge computing projects"
    url: https://www.eclipse.org/topics/edge-and-iot/
  - title: "AWS IoT Greengrass documentation"
    url: https://docs.aws.amazon.com/greengrass/
  - title: "K3s: lightweight Kubernetes"
    url: https://docs.k3s.io/
---

## Why this matters

"Should this run on the device, the gateway or in the cloud?" is the central architecture question in IoT. Put too much in the cloud and the system is slow, expensive and fails when the connection drops; put too much at the edge and you have thousands of hard-to-update mini-servers. Clear criteria make the decision repeatable.

## Where should work happen?

| Criterion | Edge (device or gateway) | Cloud |
|---|---|---|
| Latency needed | Milliseconds (control loops, safety) | Seconds to hours |
| Connectivity | Must work offline | Can rely on connection |
| Data volume | High-rate raw data (vibration, video, audio) | Aggregates, events, samples |
| Privacy / sovereignty | Personal data, video, regulated data stays local | Anonymised or permitted data |
| Compute needs | Light inference, filtering, rules | Training, fleet analytics, long history |
| Update frequency | Rarely changing logic | Frequently changing logic |
| Cross-site view | Local only | Fleet-wide comparisons |

A common split: **devices** sample and do basic filtering; **gateways** aggregate, translate protocols, run rules and ML inference, buffer during outages; **cloud** stores history, trains models, runs dashboards, integrations and fleet management.

## Gateways

A gateway typically:

- speaks **local protocols** (BLE, Zigbee/Thread, LoRa, Modbus, OPC UA) and **uplink protocols** (MQTT over TLS, HTTPS);
- **translates** and normalises data (units, timestamps, device IDs);
- runs **local logic**: thresholds, alarms, control loops, ML inference;
- **buffers** data when offline and forwards it later in order;
- hosts a **local broker** (Mosquitto) and sometimes a local dashboard;
- is itself managed: secure boot, remote updates (often containers: Docker, K3s, AWS IoT Greengrass, Azure IoT Edge), monitoring.

## Store and forward

Offline tolerance is essential. A gateway keeps unsent messages in durable storage and sends them when the link returns, with original timestamps:

```python
import collections, json

class StoreAndForward:
    def __init__(self, max_items=1000):
        self.queue = collections.deque(maxlen=max_items)        # oldest dropped first if storage fills
        self.dropped = 0
    def publish(self, msg, online, send):
        if len(self.queue) == self.queue.maxlen: self.dropped += 1
        self.queue.append(msg)
        if online: self.flush(send)
    def flush(self, send):
        while self.queue: send(self.queue.popleft())

sent = []
gw = StoreAndForward(max_items=5)
link = [True, True, False, False, False, False, False, False, False, True]   # link status at each minute
for minute, online in enumerate(link):
    gw.publish({"ts": f"10:{minute:02d}", "temp": 20 + minute * 0.1}, online, sent.append)
print("sent in order:", [m["ts"] for m in sent])
print("lost while offline (buffer of 5 filled):", gw.dropped)
```

```text
sent in order: ['10:00', '10:01', '10:05', '10:06', '10:07', '10:08', '10:09']
lost while offline (buffer of 5 filled): 3
```

A seven-minute outage with a five-item buffer lost three readings (10:02 to 10:04, the oldest ones). Size buffers for the **longest plausible outage** (days for remote sites), use durable storage (files, SQLite) so a reboot doesn't lose data, and decide what to drop first (oldest, or downsample before dropping).

## Edge platforms

- **Containers on Linux gateways** (Docker, K3s, balena) for deploying and updating edge apps.
- **Cloud edge runtimes**: AWS IoT Greengrass, Azure IoT Edge connect to their clouds.
- **Open source**: Eclipse Kura, EdgeX Foundry, Node-RED for flows.
- **Industrial edge** PCs with real-time capabilities and OT protocol support.

## Common mistakes

- **Cloud-only logic** for things that must work offline or within milliseconds.
- **Unmanaged edge devices** without updates or monitoring.
- **In-memory buffers** that lose data on reboot.
- **Timestamps assigned on arrival in the cloud** instead of at measurement time.
- **Duplicating business logic** inconsistently between edge and cloud.

## Try it

A pump station must stop the pump within 1 second if pressure exceeds a limit, and the utility wants daily efficiency reports. Split the work.

Possible answer: the local controller (PLC or MCU) implements the pressure trip directly, independent of any network; the gateway collects pressure, flow and energy data, computes per-minute aggregates, raises alarms and buffers data on disk during outages; the cloud stores history, computes daily efficiency reports and compares stations, and pushes configuration changes (with approval) back to gateways.

## Summary

- Decide placement by latency, connectivity, data volume, privacy, compute and change frequency; most systems split work across device, gateway and cloud.
- Gateways translate protocols, run local logic, buffer and forward, and must themselves be managed.
- Design for offline operation with durable store-and-forward sized for real outages and measurement-time timestamps.

## Key terms

- **Edge gateway:** A device connecting local devices to the cloud and processing data.
- **Store and forward:** Buffering data while offline and sending it later.
- **Protocol translation:** Converting between device and network protocols.
- **Edge runtime:** Software platform for deploying apps to edge devices.
- **Measurement timestamp:** Time when data was measured, not received.
