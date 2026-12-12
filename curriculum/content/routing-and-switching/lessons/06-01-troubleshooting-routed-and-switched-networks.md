---
title: Troubleshooting routed and switched networks
module: 6
position: 1
minutes: 30
objectives:
  - Apply a layered troubleshooting method
  - Use show commands, debug and packet captures
  - Resolve common VLAN, STP and routing faults
skills: [network-troubleshooting, lan-switching, ip-routing]
sources:
  - title: "Cisco: Troubleshooting LAN switching environments"
    url: https://www.cisco.com/c/en/us/support/docs/lan-switching/spanning-tree-protocol/12013-17.html
  - title: "Wireshark user's guide"
    url: https://www.wireshark.org/docs/wug_html_chunked/
  - title: "Cisco: Embedded Packet Capture"
    url: https://www.cisco.com/c/en/us/support/docs/ios-nx-os-software/ios-embedded-packet-capture/116045-productconfig-epc-00.html
---

## Why this matters

When the network breaks, everyone waits for you. A calm, layered method and knowing which command answers which question turns an outage into a short incident. This lesson pulls together everything in the course into a troubleshooting toolkit.

## A layered method

Define the problem precisely (who, what, since when, what changed), then pick an approach:

- **Bottom up:** physical → data link → network → transport → application. Thorough; good when you don't know where to start.
- **Top down:** start at the application. Good when lower layers obviously work for others.
- **Divide and conquer:** start at layer 3 (ping/traceroute) and go up or down based on the result. Usually fastest.
- **Follow the path:** trace the packet hop by hop, checking each device's tables in both directions.
- **Compare configurations** with a working device or the last backup (many outages follow changes).

## Commands by layer

| Layer | Questions | Commands |
| --- | --- | --- |
| 1 Physical | Link up? Errors? Right speed/duplex? Optics OK? | `show interfaces status`, `show interfaces gi1/0/1` (CRC, input errors), `show interfaces transceiver`, `show cdp/lldp neighbors` |
| 2 Data link | Right VLAN? Trunk allowing it? STP blocking? MAC learned? | `show vlan brief`, `show interfaces trunk`, `show spanning-tree vlan X`, `show mac address-table address <mac>`, `show etherchannel summary` |
| 3 Network | Address/mask/gateway right? Route present? Neighbours up? ARP resolved? | `show ip interface brief`, `show ip route <dest>`, `show ip ospf neighbor`, `show ip bgp summary`, `show arp`, `ping`, `traceroute` |
| 4+ | ACLs, NAT, services | `show access-lists`, `show ip nat translations`, `show ip dhcp binding`, application tests (`telnet host 443`, `curl`) |

Use **extended ping** (`ping 10.2.0.1 source vlan 10`) to test from a specific interface, which checks return routing too.

## Debugs and captures

- `debug` commands show live events (`debug ip ospf adj`, `debug ip dhcp server packet`) but can overload a busy router's CPU: use with filters, in quiet periods, and `undebug all` afterwards. Send logs to a buffer, not the console.
- **Packet captures** prove what's actually on the wire: SPAN/mirror ports to a laptop with Wireshark, Embedded Packet Capture on Cisco devices, `tcpdump` on Linux/FRR routers.
- **Logs:** `show logging` and the central syslog server (with NTP-synced timestamps) show flaps, err-disables, STP changes and neighbour changes.

## Common faults and fingerprints

| Fault | Fingerprint |
| --- | --- |
| Duplex mismatch | Slow, late collisions/CRC errors on one side |
| Bad cable/optic | CRC errors, link flapping |
| Wrong access VLAN | Host gets an address from the wrong subnet or none |
| VLAN missing on trunk | Works on one switch only |
| Native VLAN mismatch | CDP log messages; odd connectivity |
| STP loop | High CPU and link utilisation everywhere, MAC flapping logs |
| Port err-disabled | BPDU Guard, port security or UDLD triggered |
| Missing route / return route | Traceroute stops; one-way traffic |
| Routing loop | Traceroute repeats the same hops until TTL expires |
| OSPF neighbour down | Mismatch (lesson 4.1), interface down, ACL |
| ACL blocking | Hit counts increase on a deny entry |
| NAT issue | No translations or wrong inside/outside |

## Fix, verify, document

Make one change at a time with a rollback plan (`reload in`, config archive). Verify from the user's perspective. Record the root cause and fix; if it could recur, add monitoring or prevention (BPDU Guard, config standards).

## Common mistakes

- **Jumping to conclusions** without checking the basics (cable, VLAN).
- **Checking only one direction** of a path.
- **Running heavy debugs** on production routers.
- **Fixing without documenting**, so the same outage happens again.

## Try it

Users in VLAN 30 on SW3 suddenly can't reach anything; other VLANs on SW3 work. The SVI for VLAN 30 is on DIST1. What do you check, in order?

Possible answer: Do hosts have correct addresses (DHCP from VLAN 30's scope)? `show vlan brief` on SW3 (VLAN 30 present, ports assigned); `show interfaces trunk` on SW3 and DIST1 (VLAN 30 allowed and forwarding, not pruned or STP-blocked); `show spanning-tree vlan 30` for blocking/root changes; `show ip interface brief` on DIST1 (interface vlan 30 up/up); `show mac address-table vlan 30` on both; check recent changes and logs (a trunk allowed-list edit without `add` is a classic cause).

## Summary

- Define the problem, then go bottom up, top down, divide and conquer, or follow the path.
- Map questions at each layer to the right show commands; use debugs carefully and captures for proof.
- Recognise common fingerprints; fix one change at a time, verify and document.

## Key terms

- **Divide and conquer:** Starting at the middle layer and narrowing down.
- **Extended ping:** Ping with a chosen source interface and options.
- **SPAN:** Switch port mirroring for packet capture.
- **err-disabled:** A port shut down by a protection feature.
- **Routing loop:** Packets circulating between routers until TTL expires.
