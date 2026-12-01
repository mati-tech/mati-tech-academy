---
title: Switching and VLANs
module: 5
position: 1
minutes: 25
objectives:
  - Explain how a switch learns MAC addresses and forwards, floods or filters frames
  - Explain broadcast domains and why large flat networks are a problem
  - Explain what VLANs are, why they're used, and what access and trunk ports are
skills: [switching-routing]
sources:
  - title: "Wikipedia: Network switch"
    url: https://en.wikipedia.org/wiki/Network_switch
  - title: "Wikipedia: IEEE 802.1Q (VLAN tagging)"
    url: https://en.wikipedia.org/wiki/IEEE_802.1Q
  - title: "Wikipedia: Broadcast domain"
    url: https://en.wikipedia.org/wiki/Broadcast_domain
---

## Why this matters

Switches carry almost all the traffic inside offices, schools and data centres. Understanding how they decide where to send each frame explains how a LAN works and why it sometimes doesn't. **VLANs** let one set of switches act as several separate networks, which is how organisations keep guests, staff, phones and cameras apart. You'll meet them in every network job.

## How a switch forwards frames

A switch keeps a **MAC address table** (also called the CAM table): which MAC address is reachable through which port. It builds it automatically by **learning**:

1. **Learn:** when a frame arrives, the switch notes its **source** MAC address and the port it came in on.
2. **Forward or filter:** it looks up the **destination** MAC address. If it's in the table, the switch sends the frame **only** out of that port. (If the destination is on the same port the frame came from, it's dropped: filtered.)
3. **Flood:** if the destination isn't in the table yet, or it's the broadcast address `ff:ff:ff:ff:ff:ff`, the switch sends the frame out of **every** port except the one it came in on.

### Example

A switch has a laptop A on port 1, a printer B on port 2 and a PC C on port 3. The table is empty.

| Step | Frame | Switch learns | Switch does |
| --- | --- | --- | --- |
| 1 | A → B | A is on port 1 | B unknown: **floods** to ports 2 and 3 |
| 2 | B → A (the reply) | B is on port 2 | A is known: **forwards** only to port 1 |
| 3 | A → B again | (already known) | B is known: **forwards** only to port 2 |

After a short time, the switch knows every device and traffic goes only where it's needed. Entries age out after a few minutes of silence, so the table stays current when devices move.

## Broadcast domains

Broadcasts (ARP requests, DHCP Discovers) are flooded to **every** port. All devices that receive each other's broadcasts form a **broadcast domain**. A switch doesn't split broadcast domains; a **router** does (it doesn't forward broadcasts).

In a large flat network with hundreds of devices, broadcasts reach everyone, which wastes bandwidth, and any device can reach any other directly, which is a security problem. You could buy separate switches for each group, but that's expensive and inflexible. VLANs solve this in software.

## VLANs

A **VLAN** (virtual LAN) splits one physical switch, or a group of switches, into several separate logical networks. Each VLAN has a number (1–4094) and is its own broadcast domain, usually with its own IP subnet.

| VLAN | Name | Subnet |
| --- | --- | --- |
| 10 | Staff | 10.0.10.0/24 |
| 20 | Guests | 10.0.20.0/24 |
| 30 | Cameras | 10.0.30.0/24 |

Devices in different VLANs can't talk to each other directly even if they're plugged into the same switch. Traffic between VLANs must go through a **router** (or a layer 3 switch), where a firewall can decide what's allowed: guests reach the internet but not the staff network.

### Access and trunk ports

- An **access port** belongs to **one** VLAN. A normal device (a PC, a printer) plugs into an access port and doesn't know VLANs exist.
- A **trunk port** carries **many** VLANs over one cable, between switches or from a switch to a router. Each frame on a trunk gets a small **tag** saying which VLAN it belongs to. The tagging standard is **IEEE 802.1Q**.

```text
[Staff PC]--(access, VLAN 10)--[Switch 1]==(trunk: VLANs 10, 20, 30)==[Switch 2]--(access, VLAN 20)--[Guest AP]
                                     ||
                               (trunk to router: routes between VLANs, firewall rules)
```

> [!TIP]
> Wi-Fi works the same way: one access point can broadcast several networks (SSIDs), such as "Office" and "Office-Guest", each mapped to a different VLAN.

## Try it

A switch has just been switched on. Devices A (port 1), B (port 2) and C (port 3) are connected. Write the MAC address table after these frames, and say whether each frame was forwarded or flooded: A → C; C → A; B → broadcast; A → B.

Answers: A → C flooded (learns A/1); C → A forwarded to 1 (learns C/3); B → broadcast flooded to 1 and 3 (learns B/2); A → B forwarded to 2. Table: A/1, B/2, C/3.

## Summary

- A switch learns source MAC addresses, forwards to known destinations, and floods unknown and broadcast frames.
- All devices that receive each other's broadcasts form a broadcast domain; routers separate them.
- VLANs split switches into separate logical networks, each a broadcast domain with its own subnet.
- Access ports carry one VLAN; trunk ports carry many, with 802.1Q tags.
- Traffic between VLANs goes through a router, where it can be filtered.

## Key terms

- **MAC address table:** A switch's list of which MAC address is on which port.
- **Flooding:** Sending a frame out of every port except the incoming one.
- **Broadcast domain:** The group of devices that receive each other's broadcasts.
- **VLAN:** A virtual LAN, a separate logical network on shared switches.
- **Access port / trunk port:** A switch port carrying one VLAN / many tagged VLANs.
- **802.1Q:** The standard for tagging frames with their VLAN number.
