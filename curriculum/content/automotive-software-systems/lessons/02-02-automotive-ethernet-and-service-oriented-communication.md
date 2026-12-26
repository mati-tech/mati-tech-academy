---
title: Automotive Ethernet and service-oriented communication
module: 2
position: 2
minutes: 45
objectives:
  - Describe automotive Ethernet variants
  - Explain SOME/IP and service discovery
  - Plan bandwidth and latency
skills: [automotive-ee-communication]
sources:
  - title: "AUTOSAR: SOME/IP protocol specification"
    url: https://www.autosar.org/fileadmin/standards/R22-11/FO/AUTOSAR_PRS_SOMEIPProtocol.pdf
  - title: "OPEN Alliance: automotive Ethernet specifications"
    url: https://opensig.org/
  - title: "IEEE 802.1 Time-Sensitive Networking (TSN) task group"
    url: https://1.ieee802.org/tsn/
---

## Why this matters

Cameras, lidars, high-resolution displays, central computers and over-the-air updates need far more bandwidth than CAN's megabit or so. **Automotive Ethernet** brings 10 Mbit/s to 10 Gbit/s over lightweight single-pair cables, and with it the communication style of the software-defined vehicle: **services** that applications offer and subscribe to, instead of fixed signal frames. Understanding Ethernet variants, SOME/IP and timing is essential for zonal architectures and high-performance computers.

## Physical layers

- **100BASE-T1** and **1000BASE-T1**: 100 Mbit/s and 1 Gbit/s full duplex over a single twisted pair, designed for vehicle EMC requirements.
- **10BASE-T1S**: 10 Mbit/s multidrop (several nodes on one pair, like a bus), aimed at replacing CAN or LIN at the edges of zonal networks.
- **Multi-gigabit** (2.5G/5G/10GBASE-T1) for backbones and sensors.
- Camera links often use dedicated serial links (SerDes) or Ethernet with compression.

Above the physical layer it's standard Ethernet, IP, UDP/TCP, plus automotive protocols, switches with VLANs and **Time-Sensitive Networking (TSN)** standards for synchronised time (802.1AS), traffic shaping and bounded latency.

## SOME/IP and services

**SOME/IP** (Scalable service-Oriented MiddlewarE over IP), specified by AUTOSAR, lets ECUs offer **services** with **methods** (request/response or fire-and-forget), **events** (notifications) and **fields** (values with getter, setter and change events). **SOME/IP-SD** (service discovery) announces offered services and lets clients subscribe to event groups, so software can move between ECUs without reconfiguring every peer. **DDS** and **zenoh** are alternative middleware in some architectures.

The example encodes and parses a SOME/IP message header (16 bytes) for a "set climate temperature" request and a notification, then estimates bandwidth for camera streams and latency through Ethernet switches:

```python
import struct
TYPES = {0x00: "REQUEST", 0x01: "REQUEST_NO_RETURN", 0x02: "NOTIFICATION", 0x80: "RESPONSE", 0x81: "ERROR"}
def someip(service, method, client, session, msg_type, payload, interface_version=1, return_code=0):
    length = 8 + len(payload)                                   # bytes after the length field
    return struct.pack(">HHIHHBBBB", service, method, length, client, session, 1, interface_version, msg_type, return_code) + payload
def parse(msg):
    service, method, length, client, session, proto, iface, mtype, rc = struct.unpack(">HHIHHBBBB", msg[:16])
    kind = "event" if method & 0x8000 else "method"
    return dict(service=hex(service), method=hex(method), kind=kind, length=length, client=hex(client), session=session,
                protocol=proto, type=TYPES[mtype], return_code=rc, payload=msg[16:].hex())
req = someip(0x1234, 0x0001, 0x00A1, 7, 0x00, struct.pack(">h", 215))          # set cabin temperature to 21.5 degC (x10)
evt = someip(0x1234, 0x8002, 0x0000, 0, 0x02, struct.pack(">hB", 198, 3))       # event: current temperature 19.8, fan level 3
for m in (req, evt): print(len(m), "bytes:", m.hex(" "), "\n   ", parse(m))
cams = {"front 8 MP, compressed": 8e6 * 12 * 30 / 40, "4 surround 3 MP, compressed": 4 * 3e6 * 12 * 30 / 30, "driver monitor 1 MP raw": 1e6 * 10 * 30}
for name, bps in cams.items(): print(f"{name:30} {bps / 1e6:7.1f} Mbit/s")
total = sum(cams.values())
print(f"total {total / 1e6:.0f} Mbit/s -> needs {'1000BASE-T1 or faster' if total > 100e6 else '100BASE-T1'} backbone links")
frame_bits = (1500 + 38) * 8
for hops in (1, 3):
    for rate in (100e6, 1e9):
        print(f"{hops} switch hop(s) at {rate / 1e6:5.0f} Mbit/s: store-and-forward delay for a full frame ~{hops * frame_bits / rate * 1e6:6.1f} us")
```

```text
18 bytes: 12 34 00 01 00 00 00 0a 00 a1 00 07 01 01 00 00 00 d7 
    {'service': '0x1234', 'method': '0x1', 'kind': 'method', 'length': 10, 'client': '0xa1', 'session': 7, 'protocol': 1, 'type': 'REQUEST', 'return_code': 0, 'payload': '00d7'}
19 bytes: 12 34 80 02 00 00 00 0b 00 00 00 00 01 01 02 00 00 c6 03 
    {'service': '0x1234', 'method': '0x8002', 'kind': 'event', 'length': 11, 'client': '0x0', 'session': 0, 'protocol': 1, 'type': 'NOTIFICATION', 'return_code': 0, 'payload': '00c603'}
front 8 MP, compressed            72.0 Mbit/s
4 surround 3 MP, compressed      144.0 Mbit/s
driver monitor 1 MP raw          300.0 Mbit/s
total 516 Mbit/s -> needs 1000BASE-T1 or faster backbone links
1 switch hop(s) at   100 Mbit/s: store-and-forward delay for a full frame ~ 123.0 us
1 switch hop(s) at  1000 Mbit/s: store-and-forward delay for a full frame ~  12.3 us
3 switch hop(s) at   100 Mbit/s: store-and-forward delay for a full frame ~ 369.1 us
3 switch hop(s) at  1000 Mbit/s: store-and-forward delay for a full frame ~  36.9 us
```

The 16-byte header identifies service and method (event IDs have the top bit set), the client and session for matching responses, and the message type; the payload carries serialised parameters. Camera streams quickly exceed 100 Mbit/s even compressed, so backbones and sensor links need gigabit-class Ethernet. Each switch stores and forwards every frame, adding about 12 µs per hop for a full frame at 1 Gbit/s but over 120 µs at 100 Mbit/s, before any queuing behind other traffic: that's what TSN traffic shaping and priorities are for when control data shares links with video.

## Common mistakes

- **Treating in-vehicle Ethernet like office IT** (no time synchronisation, no bounded latency, broadcast storms).
- **Ignoring queuing delay** when video shares links with control traffic.
- **Unversioned service interfaces**, breaking compatibility between ECU software releases.
- **No security**: use MACsec, TLS/DTLS or SecOC and firewalling in switches and gateways.
- **Oversized subscriptions** sending events nobody needs.

## Try it

A central computer must receive a brake-pedal position every 5 ms with less than 1 ms latency through two switches, on links that also carry camera video. What would you configure?

Possible answer: give the control traffic its own VLAN with a high priority class (802.1Q priority), use TSN features (credit-based or time-aware shaping, 802.1Qbv) so video can't delay it beyond a bound, synchronise clocks with 802.1AS, size links (gigabit backbone) so worst-case queuing plus store-and-forward stays well under 1 ms, keep the message small and periodic, protect it with authentication, and verify worst-case latency by analysis and measurement.

## Summary

- Automotive Ethernet (10BASE-T1S to multi-gigabit) supplies bandwidth for sensors, central computers and updates.
- SOME/IP provides methods, events and fields with service discovery for service-oriented architectures.
- Plan bandwidth and worst-case latency; use VLANs, priorities and TSN for mixed traffic, and secure communication.

## Key terms

- **100BASE-T1 / 1000BASE-T1:** Single-pair automotive Ethernet at 100 Mbit/s and 1 Gbit/s.
- **10BASE-T1S:** Multidrop single-pair Ethernet at 10 Mbit/s.
- **SOME/IP:** AUTOSAR's service-oriented middleware over IP.
- **Service discovery:** Announcing and finding services at runtime.
- **TSN:** Time-Sensitive Networking standards for synchronised, bounded-latency Ethernet.
