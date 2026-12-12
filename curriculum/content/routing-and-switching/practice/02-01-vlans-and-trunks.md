---
title: Build a switched network lab
kind: homework
submit: text
points: 20
minutes: 150
---

## Task

Use Cisco Packet Tracer, GNS3/CML or another lab tool.

1. Build two access switches and two distribution switches in a square with redundant links, plus PCs in VLANs 10 (staff), 20 (guests) and 99 (management).
2. Configure VLANs, access ports, 802.1Q trunks with an unused native VLAN and pruned allowed lists, disable DTP, park unused ports.
3. Configure Rapid PVST+ with DIST1 as root for VLAN 10 and DIST2 for VLAN 20; PortFast and BPDU Guard on edge ports.
4. Bundle the link between the distribution switches with LACP.
5. Show `show vlan brief`, `show interfaces trunk`, `show spanning-tree vlan 10` and `show etherchannel summary` outputs and explain each port's STP role.
6. Unplug a link and record how long connectivity is lost (continuous ping).

## What to hand in

A text answer with your configurations, the show outputs with explanations and the failover test result.

## How it's graded

| Criterion | Points |
| --- | --- |
| VLANs and trunks correctly configured and secured | 5 |
| STP root placement and edge protection | 5 |
| Working LACP bundle | 3 |
| Correct explanation of port roles | 4 |
| Failover test and explanation | 3 |
