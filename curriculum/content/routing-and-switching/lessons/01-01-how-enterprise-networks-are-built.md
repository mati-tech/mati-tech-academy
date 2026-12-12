---
title: How enterprise networks are built
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Describe access, distribution and core layers
  - Compare campus, branch and data centre designs
  - Choose between layer 2 and layer 3 boundaries
skills: [switching-routing, lan-switching]
sources:
  - title: "Cisco: Campus LAN and Wireless LAN Solution Design Guide"
    url: https://www.cisco.com/c/en/us/td/docs/solutions/CVD/Campus/cisco-campus-lan-wlan-design-guide.html
  - title: "Cisco CCNA 200-301 exam topics"
    url: https://learningnetwork.cisco.com/s/ccna-exam-topics
---

## Why this matters

A home network is one router and a few devices. A university, hospital or bank connects thousands of devices across buildings and sites, and must keep working when a cable or switch fails. Before configuring anything, you need to see how these networks are organised, because every later topic (VLANs, spanning tree, OSPF) exists to solve a problem in this design.

## The hierarchical model

Enterprise campus networks are built in layers, each with a clear job:

| Layer | Job | Typical devices |
| --- | --- | --- |
| **Access** | Connect end devices: PCs, phones, printers, access points, cameras | Many layer 2 switches with PoE, one per wiring closet |
| **Distribution** | Aggregate access switches, route between VLANs, apply policy (ACLs), provide redundancy | Pairs of multilayer (layer 3) switches per building |
| **Core** | Fast transport between buildings, data centre and internet edge | Very fast layer 3 switches, kept simple |

Small sites **collapse** core and distribution into one pair of switches (the **collapsed core**, the most common design for medium organisations).

```text
                 [Internet]
                     |
              [Edge routers / firewalls]
                     |
           [Core A]=======[Core B]
            /     \       /     \
     [Dist 1A]==[Dist 1B]   [Dist 2A]==[Dist 2B]     (per building)
      /   |   \               /    \
  [Acc] [Acc] [Acc]        [Acc]  [Acc]               (per floor)
   |      |     |
  PCs  phones  APs
```

**Redundancy:** two uplinks from every access switch, pairs of distribution and core switches, so one failure doesn't cut anyone off. This creates loops, which is why spanning tree (or routing) is needed.

## Layer 2 vs layer 3 boundaries

Where does switching stop and routing start?

- **Traditional:** VLANs span from access to distribution; distribution switches route between VLANs and run a gateway redundancy protocol (HSRP/VRRP). Spanning tree blocks redundant links.
- **Routed access:** access switches route too; links between layers are routed, so no spanning-tree blocking and faster failover, but VLANs can't stretch between closets.
- **Fabric designs** (SD-Access, EVPN-VXLAN) overlay layer 2 on a routed underlay to get both.

Rule of thumb: keep layer 2 domains **small** (failures and broadcasts stay local), route as close to the edge as practical.

## Other places in the network

- **Branch offices:** a router or SD-WAN appliance, a firewall, one or two switches, connected to headquarters by VPN over the internet, MPLS, or SD-WAN.
- **Data centres:** **spine-leaf** design: every leaf (top-of-rack) switch connects to every spine, giving equal-cost paths for server-to-server ("east-west") traffic, usually fully routed with BGP or OSPF.
- **Internet edge:** routers peering with ISPs (often BGP), firewalls, DMZ.
- **WAN:** connecting sites (lesson on BGP and the SD-WAN notes later).

## Planning questions

Before building: how many users and devices per area, which device types (phones need PoE and QoS), growth, which applications are critical, what availability is needed, the budget, and how it will be managed and monitored.

## Common mistakes

- **One giant flat VLAN** across the whole site: broadcast storms and loops affect everyone.
- **No redundancy** for the distribution and core.
- **Redundancy without understanding spanning tree**, causing loops.
- **Undocumented networks**, which nobody can troubleshoot later.

## Try it

A school has three buildings, each with four floors and about 300 devices per building. Sketch a design and say where routing between VLANs happens.

Possible answer: Two core/distribution switches (collapsed core) in the main building, connected to a pair of distribution switches per building (or directly to access switches in a small school), with an access switch per floor, each dual-homed by fibre. VLANs for staff, students, phones, Wi-Fi and cameras per building; inter-VLAN routing on the distribution (layer 3) switches with HSRP/VRRP for gateway redundancy; firewall and internet edge connected to the core.

## Summary

- Campus networks use access, distribution and core layers; small sites collapse core and distribution.
- Redundant links need loop prevention; keep layer 2 domains small and route close to the edge.
- Branches, data centres (spine-leaf), the internet edge and WAN each have their own patterns.

## Key terms

- **Access / distribution / core:** Layers of the hierarchical model.
- **Collapsed core:** Combining core and distribution in one layer.
- **Multilayer switch:** A switch that can also route.
- **Spine-leaf:** Data centre design where every leaf connects to every spine.
- **East-west traffic:** Traffic between servers inside a data centre.
