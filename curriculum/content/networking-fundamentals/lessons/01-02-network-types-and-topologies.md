---
title: Network types and topologies
module: 1
position: 2
minutes: 20
objectives:
  - Compare PANs, LANs, WLANs, MANs and WANs
  - Describe bus, star, ring, mesh and hybrid topologies
  - Explain why most modern networks use a star topology
skills: [network-models]
sources:
  - title: "Wikipedia: Network topology"
    url: https://en.wikipedia.org/wiki/Network_topology
  - title: "Wikipedia: Local area network"
    url: https://en.wikipedia.org/wiki/Local_area_network
---

## Why this matters

When you design, buy for or troubleshoot a network, the first questions are: how big is it, who owns it, and how are the devices connected? The words in this lesson (LAN, WAN, star, mesh) appear in every job advert, exam and network diagram.

## Network types by size

| Type | Covers | Example | Usually owned by |
| --- | --- | --- | --- |
| **PAN** (personal area network) | A few metres around one person | Phone with Bluetooth earbuds and a watch | You |
| **LAN** (local area network) | A home, an office, a school building | The office network with its computers and printers | The organisation |
| **WLAN** (wireless LAN) | The same, over Wi-Fi | Home or café Wi-Fi | The organisation |
| **MAN** (metropolitan area network) | A city or campus | A university connecting its buildings across a city | A city, university or provider |
| **WAN** (wide area network) | Countries and continents | A bank's network linking branches in many cities; the internet itself | Usually rented from telecom providers |

The key difference between a LAN and a WAN isn't only distance: a LAN is usually owned and run by one organisation and is fast and cheap per device, while WAN links usually cross land you don't own, so they're rented from providers and cost more per unit of speed.

The **internet** is the largest WAN: a network of networks, connecting millions of LANs through internet service providers.

## Topologies: how devices are connected

The **topology** is the shape of the connections. The **physical** topology is how the cables or radio links actually run; the **logical** topology is how data flows. Common shapes:

| Topology | Shape | Pros | Cons |
| --- | --- | --- | --- |
| **Bus** | Every device on one shared cable | Simple, little cable | One cable break stops everything; collisions; now historical |
| **Ring** | Each device connected to the next in a circle | Predictable | A single break can stop the ring unless it's doubled |
| **Star** | Every device connected to a central switch or access point | Easy to add devices; one broken cable affects only one device | The centre is a single point of failure |
| **Mesh** | Devices connected to many others (full mesh: to all others) | Many paths, so very resilient | Lots of links; expensive |
| **Hybrid** | A mix, such as stars connected together | Flexible, scales well | More complex |

### Why star wins on the LAN

Almost every modern wired and wireless LAN is a **star**: each computer has its own cable to a switch, or its own radio link to an access point. If one cable fails, only that computer is affected, and adding a device is just plugging it in. Big networks connect many stars together (a hybrid, often called an **extended star** or a tree).

**Mesh** designs are used where failure isn't acceptable: the core links between internet providers' routers, and home "mesh Wi-Fi" systems where several access points relay for each other.

> [!TIP]
> A **single point of failure** is any part whose failure stops the whole network. Network designers look for them and add a second path (redundancy) where the cost of downtime is high.

## Example: a small company

- Each floor of the office has a switch; computers, phones and printers connect to it with cables (a **star** per floor).
- The floor switches connect to a core switch in the server room (an **extended star**).
- Wi-Fi access points on each floor give laptops a **WLAN**.
- A router connects the office LAN to the internet through a provider (a **WAN** link), with a second mobile connection as a backup.

## Try it

Draw your home network: the router, every device that connects to it, and how (cable or Wi-Fi). Which topology is it? What is its single point of failure?

## Summary

- PAN, LAN, WLAN, MAN and WAN describe networks from personal to worldwide size.
- LANs are owned by one organisation; WAN links are usually rented from providers; the internet is the largest WAN.
- Topologies: bus, ring, star, mesh and hybrid.
- Modern LANs are stars (or extended stars); critical cores use mesh-like designs for redundancy.

## Key terms

- **LAN:** A local network in one building or site, run by one organisation.
- **WAN:** A network spanning cities or countries, usually over rented links.
- **Topology:** The shape of a network's connections.
- **Star topology:** Every device connects to a central device.
- **Mesh topology:** Devices connect to many others, giving several paths.
- **Single point of failure:** A component whose failure stops the whole system.
