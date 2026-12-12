---
title: EtherChannel and gateway redundancy
module: 2
position: 3
minutes: 25
objectives:
  - Bundle links with LACP
  - Explain first-hop redundancy with HSRP and VRRP
  - Verify bundles and failover
skills: [lan-switching, switching-routing]
sources:
  - title: "Cisco: EtherChannel configuration guide"
    url: https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-9/configuration_guide/lyr2/b_179_lyr2_9300_cg/configuring_etherchannels.html
  - title: "RFC 5798: Virtual Router Redundancy Protocol (VRRP) Version 3"
    url: https://www.rfc-editor.org/rfc/rfc5798
---

## Why this matters

Spanning tree blocks redundant links, so you pay for bandwidth you can't use. EtherChannel bundles links into one logical link (all forwarding, one STP port). And every host's default gateway is a single IP address: if that router fails, the subnet is cut off unless gateways are redundant. These two features make access-distribution connections fast and resilient.

## EtherChannel

Bundle 2–8 physical links into a **port-channel**:

- STP sees one link, so nothing blocks.
- Bandwidth adds up across flows (each flow uses one member, chosen by a **hash** of MAC/IP/port; a single flow can't exceed one link's speed).
- If a member fails, traffic shifts to the others with no STP change.

Negotiation: **LACP** (IEEE 802.3ad, modes active/passive; use this), PAgP (Cisco), or static "on" (no negotiation; risky).

```text
interface range gi1/0/47 - 48
 channel-group 1 mode active          ! LACP
interface port-channel 1
 switchport mode trunk
 switchport trunk allowed vlan 10,20,30,99
```

Members must match: speed, duplex, mode (access/trunk), allowed and native VLANs.

```text
show etherchannel summary     ! flags: P = bundled, s = suspended, D = down
show lacp neighbor
```

**Multi-chassis** EtherChannel (StackWise Virtual, vPC, MLAG) lets an access switch bundle links to *two* distribution switches, combining redundancy with no blocking.

## First-hop redundancy protocols

Two distribution switches share a **virtual IP** (and virtual MAC) used as hosts' default gateway. One is **active**, the other **standby**; if the active fails, the standby takes over in seconds, and hosts never notice.

| Protocol | Notes |
| --- | --- |
| **HSRP** | Cisco; active/standby; virtual MAC 0000.0c07.acXX (v1) |
| **VRRP** | Open standard (RFC 5798); master/backup; the virtual IP can be a real interface address |
| **GLBP** | Cisco; load-balances across gateways |

```text
! DIST1
interface vlan 10
 ip address 10.1.10.2 255.255.255.0
 standby version 2
 standby 10 ip 10.1.10.1
 standby 10 priority 110
 standby 10 preempt
 standby 10 track gi1/0/1 decrement 20   ! lower priority if the uplink fails
! DIST2: ip 10.1.10.3, standby 10 ip 10.1.10.1, priority 100, preempt
```

**Align STP and FHRP:** make DIST1 the STP root *and* HSRP active for the same VLANs (and DIST2 for others), so traffic takes the shortest path.

```text
show standby brief
```

## Common mistakes

- **Mismatched member settings**, leaving ports suspended.
- **Static "on" mode** with misconfiguration creating loops.
- **No preempt**, so the preferred router doesn't take back over after recovery.
- **STP root on DIST2 while HSRP active on DIST1**, causing traffic to cross an extra link.

## Try it

`show etherchannel summary` shows Po1 with Gi1/0/47(P) and Gi1/0/48(s). What does that mean and what do you check?

Possible answer: Gi1/0/47 is bundled, Gi1/0/48 is suspended because its configuration doesn't match the channel or the far end (speed/duplex, trunk/access mode, allowed or native VLANs, LACP mode, or it's connected to a different switch). Compare `show run interface` for both members and both ends.

## Summary

- EtherChannel (LACP) bundles links into one logical link: more bandwidth, no STP blocking, fast failover.
- HSRP/VRRP give hosts a virtual gateway that survives a router failure; use priority, preempt and tracking.
- Align STP root and FHRP active roles per VLAN.

## Key terms

- **EtherChannel / port-channel:** A bundle of links acting as one.
- **LACP:** Standard link aggregation protocol.
- **FHRP:** First-hop redundancy protocol.
- **HSRP / VRRP:** Gateway redundancy protocols.
- **Preempt:** Letting a higher-priority router reclaim the active role.
