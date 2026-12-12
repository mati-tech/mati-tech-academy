---
title: Spanning Tree Protocol
module: 2
position: 2
minutes: 30
objectives:
  - Explain why loops break Ethernet networks
  - Describe root bridge election, port roles and states
  - Configure Rapid PVST+, PortFast and BPDU Guard
skills: [lan-switching, network-troubleshooting]
sources:
  - title: "Cisco: Understanding Rapid Spanning Tree Protocol (802.1w)"
    url: https://www.cisco.com/c/en/us/support/docs/lan-switching/spanning-tree-protocol/24062-146.html
  - title: "IEEE 802.1Q (includes RSTP and MSTP)"
    url: https://standards.ieee.org/ieee/802.1Q/10323/
---

## Why this matters

Redundant links between switches keep the network up when a cable fails, but Ethernet frames have no time-to-live: a broadcast in a loop circulates forever, multiplying until the network collapses within seconds (a **broadcast storm**). Spanning Tree Protocol (STP) blocks just enough links to remove loops and unblocks them when needed.

## What goes wrong without STP

- **Broadcast storms:** switches flood broadcasts out every port, including back around the loop.
- **MAC table instability:** the same source MAC appears on different ports, so the switch keeps relearning.
- **Duplicate frames** delivered to hosts.

## How STP builds the tree

Switches exchange **BPDUs** (bridge protocol data units).

1. **Elect a root bridge:** the switch with the lowest **bridge ID** (priority, default 32768 + VLAN ID, then lowest MAC). Every root-bridge port is **designated** (forwarding).
2. **Each other switch picks a root port:** its port with the lowest **path cost** to the root (cost by speed: 1 Gbit/s = 4, 10 Gbit/s = 2 in short mode). Ties: lowest neighbour bridge ID, then port ID.
3. **Each link segment picks a designated port:** the side with the lowest cost to the root.
4. **Everything else becomes alternate (blocked).**

```text
          [SW1 root, priority 24576]
           /DP                 DP\
        RP/                       \RP
     [SW2]------------------------[SW3]
        DP                     ALT (blocked)
```

SW2 and SW3 both have cost 4 via their direct links to the root; on the SW2–SW3 link, SW2 has the lower bridge ID, so its port is designated and SW3's is blocked.

## Versions

| Version | Notes |
| --- | --- |
| 802.1D STP | Original; 30–50 s convergence (listening, learning states) |
| **RSTP (802.1w)** | Rapid: converges in about a second with proposal/agreement; port roles root, designated, alternate, backup |
| **Rapid PVST+** | Cisco's RSTP per VLAN (a tree per VLAN; can load-balance VLANs over different links) |
| **MSTP (802.1s)** | Maps many VLANs to a few instances; multi-vendor |

## Configuration

```text
spanning-tree mode rapid-pvst
spanning-tree vlan 10,20 root primary          ! on DIST1 (sets priority 24576)
spanning-tree vlan 10,20 root secondary        ! on DIST2
! or: spanning-tree vlan 10 priority 4096

interface range gi1/0/1 - 46                   ! edge ports to end devices
 spanning-tree portfast                       ! forward immediately
 spanning-tree bpduguard enable               ! err-disable if a switch is plugged in
```

**Choose the root deliberately**: put it on the distribution/core switch that is also the default gateway for that VLAN. Otherwise an old access switch with a low MAC may become root and traffic takes poor paths.

Protection features: **BPDU Guard** (edge ports), **Root Guard** (ports where a root must never appear), **Loop Guard** (against unidirectional links), **storm control**.

## Verification

```text
show spanning-tree vlan 10        ! root ID, this bridge ID, port roles and states
show spanning-tree summary
show interfaces status err-disabled
```

## Common mistakes

- **Leaving root selection to chance.**
- **Disabling STP** "because it's slow": modern networks need RSTP.
- **PortFast on switch-to-switch links.**
- **Users plugging in small switches** that create loops (BPDU Guard stops them).

## Try it

Three switches: SW1 priority 32769 MAC ...aa:01, SW2 priority 32769 MAC ...aa:02, SW3 priority 4097 MAC ...aa:03. Which is root? How would you make SW1 root for VLAN 1?

Possible answer: SW3 is root (lowest priority wins before MAC). To make SW1 root: `spanning-tree vlan 1 priority 0` (or `root primary`, which picks a value lower than the current root's) on SW1, and set SW3 to a higher priority or `root secondary` if desired.

## Summary

- Layer 2 loops cause broadcast storms and MAC instability; STP blocks redundant paths.
- The lowest bridge ID becomes root; others choose root ports by path cost; extra ports block.
- Use Rapid PVST+ or MSTP, set the root deliberately, PortFast and BPDU Guard on edge ports.

## Key terms

- **BPDU:** Message switches use to run STP.
- **Root bridge:** The reference switch of the spanning tree.
- **Root / designated / alternate port:** Port roles.
- **RSTP:** Rapid Spanning Tree Protocol.
- **BPDU Guard:** Disables an edge port that receives BPDUs.
