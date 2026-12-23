---
title: IoT messaging protocols
module: 2
position: 3
minutes: 35
objectives:
  - Use MQTT topics, QoS and retained messages
  - Compare MQTT, CoAP and HTTP
  - Design topic and payload schemes
skills: [iot-architecture-connectivity]
sources:
  - title: "OASIS: MQTT Version 5.0"
    url: https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html
  - title: "RFC 7252: The Constrained Application Protocol (CoAP)"
    url: https://www.rfc-editor.org/rfc/rfc7252
  - title: "Eclipse Mosquitto"
    url: https://mosquitto.org/
---

## Why this matters

Once a device has a network, it needs a way to send telemetry and receive commands that works over unreliable links, scales to thousands of devices and doesn't waste power. **MQTT** has become the default IoT messaging protocol; **CoAP** serves very constrained devices; HTTP remains common for simple cases and APIs. Topic and payload design decides how easy the system is to extend and operate.

## MQTT in brief

MQTT is a lightweight **publish/subscribe** protocol over TCP (or WebSockets), with a **broker** in the middle (Mosquitto, EMQX, HiveMQ, VerneMQ, or cloud IoT services):

- Clients **publish** messages to **topics** (`site/kazan/greenhouse1/sensor/temp`) and **subscribe** to topic filters.
- Publishers and subscribers don't know each other; the broker routes messages.
- **QoS 0** (at most once, fire and forget), **QoS 1** (at least once, may duplicate), **QoS 2** (exactly once, more overhead).
- **Retained messages**: the broker keeps the last message on a topic and gives it to new subscribers (current state, like "online" or the latest setting).
- **Last Will and Testament**: the broker publishes a message if a client disconnects unexpectedly (`.../status = offline`).
- **Persistent sessions** queue QoS 1/2 messages for offline subscribers.
- MQTT 5 adds message expiry, user properties, shared subscriptions (load balancing consumers), reason codes and request/response patterns.

## Topic wildcards

`+` matches exactly one level; `#` matches any number of remaining levels. Topics starting with `$` (like `$SYS/`) are reserved and aren't matched by top-level wildcards. The matching rules implemented in a few lines:

```python
def matches(topic_filter: str, topic: str) -> bool:
    f, t = topic_filter.split("/"), topic.split("/")
    if t[0].startswith("$") and f[0] in ("+", "#"):
        return False                                    # $SYS etc. not matched by wildcards at the first level
    for i, part in enumerate(f):
        if part == "#":
            return True                                  # matches the rest (including the parent level)
        if i >= len(t) or (part != "+" and part != t[i]):
            return False
    return len(f) == len(t)

topics = ["site/kazan/gh1/sensor/temp", "site/kazan/gh1/sensor/humidity", "site/kazan/gh2/sensor/temp",
          "site/moscow/office/sensor/co2", "site/kazan/gh1/status", "$SYS/broker/clients/connected"]
for flt in ["site/kazan/gh1/sensor/temp", "site/kazan/+/sensor/temp", "site/+/+/sensor/#", "site/kazan/#", "#", "+/kazan/gh1/status"]:
    print(f"{flt:28} -> {[t for t in topics if matches(flt, t)]}")
```

```text
site/kazan/gh1/sensor/temp   -> ['site/kazan/gh1/sensor/temp']
site/kazan/+/sensor/temp     -> ['site/kazan/gh1/sensor/temp', 'site/kazan/gh2/sensor/temp']
site/+/+/sensor/#            -> ['site/kazan/gh1/sensor/temp', 'site/kazan/gh1/sensor/humidity', 'site/kazan/gh2/sensor/temp', 'site/moscow/office/sensor/co2']
site/kazan/#                 -> ['site/kazan/gh1/sensor/temp', 'site/kazan/gh1/sensor/humidity', 'site/kazan/gh2/sensor/temp', 'site/kazan/gh1/status']
#                            -> ['site/kazan/gh1/sensor/temp', 'site/kazan/gh1/sensor/humidity', 'site/kazan/gh2/sensor/temp', 'site/moscow/office/sensor/co2', 'site/kazan/gh1/status']
+/kazan/gh1/status           -> ['site/kazan/gh1/status']
```

## Topic and payload design

```text
{tenant}/{site}/{device_id}/telemetry          devices publish measurements (QoS 0 or 1)
{tenant}/{site}/{device_id}/status             retained "online"/"offline" (Last Will)
{tenant}/{site}/{device_id}/cmd/{name}         commands to the device (QoS 1)
{tenant}/{site}/{device_id}/cmd/{name}/result  responses
```

- Put the **device identity** in the topic, and enforce with broker **ACLs** that each device can publish only to its own topics.
- Keep topics stable and lower-case; don't put changing values (timestamps) in topics.
- Payloads: JSON is readable; for constrained links use compact binary formats (CBOR, Protocol Buffers, or packed structs):

```python
import json, struct

reading = {"t": 1798800000, "temp_c": 21.37, "rh": 48.2, "co2": 612, "batt_mv": 2987}
as_json = json.dumps(reading, separators=(",", ":")).encode()
packed = struct.pack("<IhHHH", reading["t"], round(reading["temp_c"] * 100), round(reading["rh"] * 10), reading["co2"], reading["batt_mv"])
print(f"JSON {len(as_json)} bytes: {as_json.decode()}")
print(f"packed {len(packed)} bytes: {packed.hex()}")
t, temp, rh, co2, batt = struct.unpack("<IhHHH", packed)
print("decoded:", {"t": t, "temp_c": temp / 100, "rh": rh / 10, "co2": co2, "batt_mv": batt})
```

```text
JSON 66 bytes: {"t":1798800000,"temp_c":21.37,"rh":48.2,"co2":612,"batt_mv":2987}
packed 12 bytes: 8082376b5908e2016402ab0b
decoded: {'t': 1798800000, 'temp_c': 21.37, 'rh': 48.2, 'co2': 612, 'batt_mv': 2987}
```

The packed format is about 5× smaller, which matters for LoRaWAN airtime and cellular data, at the cost of needing a documented decoder (and a version byte for future changes).

## MQTT vs CoAP vs HTTP

| | MQTT | CoAP | HTTP/REST |
|---|---|---|---|
| Model | Publish/subscribe via broker | Request/response (REST-like), plus observe | Request/response |
| Transport | TCP (TLS), WebSockets | UDP (DTLS), also TCP | TCP (TLS) |
| Overhead | Small header (2 bytes minimum) | Very small (4-byte header) | Large headers |
| Best for | Telemetry streams, commands, many subscribers | Very constrained devices, 6LoWPAN/Thread networks | Occasional uploads, APIs, integration |

Other protocols you'll meet: **LwM2M** (device management over CoAP), **AMQP** (enterprise messaging), **OPC UA** and **Modbus** in industry (lesson 6.2), and **DDS** in robotics.

## Common mistakes

- **No authentication or ACLs** on the broker (public brokers with open topics are regularly found online).
- **Everything QoS 2**, wasting bandwidth and power.
- **Changing data in topic names.**
- **Huge JSON payloads** over constrained links.
- **Ignoring retained messages and Last Will** for status.

## Try it

Design topics and QoS for a greenhouse system: 20 sensors reporting every minute, 4 irrigation valves receiving commands, and a dashboard showing current status.

Possible answer: sensors publish `agro/kazan/{device}/telemetry` with QoS 0 (losing an occasional reading is fine) or QoS 1 if every reading matters; valves subscribe to `agro/kazan/{valve}/cmd/set` with QoS 1 and publish `.../cmd/set/result`; every device publishes a retained `.../status` with a Last Will of "offline"; the dashboard subscribes to `agro/kazan/+/telemetry` and `agro/kazan/+/status`; broker ACLs restrict each device to its own topics and TLS with per-device credentials.

## Summary

- MQTT is publish/subscribe via a broker with topics, wildcards, QoS 0/1/2, retained messages, Last Will and persistent sessions.
- Design stable topics with device identity, enforce ACLs, and use compact payloads on constrained links.
- CoAP suits very constrained UDP devices; HTTP suits occasional uploads and APIs.

## Key terms

- **Broker:** The server routing MQTT messages.
- **Topic / topic filter:** Message address / subscription pattern with `+` and `#`.
- **QoS:** Delivery guarantee level.
- **Retained message:** The last message kept for new subscribers.
- **Last Will and Testament:** A message published when a client disconnects unexpectedly.
- **CoAP:** Constrained Application Protocol over UDP.
