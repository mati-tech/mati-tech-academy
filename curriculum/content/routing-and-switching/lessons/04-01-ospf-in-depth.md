---
title: OSPF in depth
module: 4
position: 1
minutes: 30
objectives:
  - Design multi-area OSPF
  - Tune costs, timers and passive interfaces
  - Troubleshoot adjacency problems
skills: [ip-routing, network-troubleshooting]
sources:
  - title: "RFC 2328: OSPF Version 2"
    url: https://www.rfc-editor.org/rfc/rfc2328
  - title: "Cisco: OSPF neighbor problems explained"
    url: https://www.cisco.com/c/en/us/support/docs/ip/open-shortest-path-first-ospf/13699-29.html
  - title: "FRRouting: OSPFv2"
    url: https://docs.frrouting.org/en/latest/ospfd.html
---

## Why this matters

Single-area OSPF works well for dozens of routers. Larger networks split into areas to keep databases small and failures contained. And the most common OSPF ticket is "neighbours won't come up": knowing the checklist solves it in minutes.

## Areas

- **Area 0 (backbone):** every other area must connect to it.
- **ABR (area border router):** sits in area 0 and another area; can **summarise** that area's routes into one advertisement.
- **ASBR (autonomous system boundary router):** injects external routes (static, BGP, default).
- Each area has its own LSDB; changes inside an area cause SPF only there, and summarised routes hide flapping subnets.

```text
        Area 1 (Branch A)          Area 0 (backbone)          Area 2 (Data centre)
   [BR-A]----[ABR1]=========[Core1]====[Core2]=========[ABR2]----[DC]
            summarise 10.2.0.0/16                       summarise 10.50.0.0/16
```

```text
router ospf 1
 area 1 range 10.2.0.0 255.255.0.0      ! on ABR1: summarise area 1
```

**Special areas** reduce LSAs further: **stub** (no external routes, default route instead), **totally stubby** (only a default), **NSSA** (stub that can still import some externals). Good for branches with a single exit.

## LSA types (OSPFv2, the common ones)

| Type | Name | From |
| --- | --- | --- |
| 1 | Router | Every router, within its area |
| 2 | Network | DR on multi-access segments |
| 3 | Summary | ABRs, routes between areas (shown as `O IA`) |
| 5 | External | ASBRs (`O E2`/`O E1`) |
| 7 | NSSA external | ASBR in an NSSA |

## Tuning

- **Costs:** set per interface (`ip ospf cost 50`) to steer traffic, for example to prefer fibre over a backup link.
- **Timers:** Hello 10 s, Dead 40 s by default on Ethernet; faster failure detection with **BFD** (milliseconds) rather than tiny timers.
- **Authentication:** `ip ospf authentication message-digest` or, better, SHA-based key chains, so rogue routers can't inject routes.
- **Passive by default**; only enable on links to other routers.

## Adjacency troubleshooting checklist

Neighbours must agree on:

| Must match | Symptom when wrong |
| --- | --- |
| Subnet and mask on the link | No neighbour at all |
| Area ID | Log message "mismatched area" |
| Hello/Dead timers | No neighbour |
| Authentication | No neighbour, authentication errors in logs |
| Stub flags (area type) | No neighbour |
| **MTU** | Stuck in **EXSTART/EXCHANGE** |
| Network type (point-to-point vs broadcast) | Adjacency but missing routes |
| Unique router IDs | Flapping, strange routes |

Also check: interface up, not passive, ACLs blocking 224.0.0.5/6 or IP protocol 89.

```text
show ip ospf neighbor
show ip ospf interface gi0/1
debug ip ospf adj              ! briefly, in a lab or maintenance window
```

## Common mistakes

- **Areas not connected to area 0.**
- **Summarising ranges that include addresses from another area.**
- **MTU mismatch** between vendors or tunnel interfaces.
- **Very short timers** causing flapping on busy links.

## Try it

Two routers are stuck in EXSTART. One is a Cisco router with MTU 1500; the other is an FRR router on a tunnel interface with MTU 1400. What's wrong and how do you fix it?

Possible answer: MTU mismatch: database description packets exceed the smaller MTU, so the exchange never completes. Make the MTUs match on both interfaces (preferred), or as a workaround use `ip ospf mtu-ignore`.

## Summary

- Multi-area OSPF uses a backbone area 0, ABRs that summarise, ASBRs for external routes and stub/NSSA areas for branches.
- Tune with costs, BFD, authentication and passive interfaces.
- Adjacency requires matching subnet, area, timers, authentication, area type and MTU.

## Key terms

- **Area 0:** The OSPF backbone.
- **ABR / ASBR:** Area border and AS boundary routers.
- **Stub area / NSSA:** Areas that limit external routes.
- **EXSTART:** Neighbour state where MTU mismatches stall adjacency.
- **BFD:** Fast failure detection protocol.
