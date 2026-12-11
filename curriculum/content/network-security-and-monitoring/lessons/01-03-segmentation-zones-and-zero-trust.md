---
title: "Segmentation, zones and zero trust"
module: 1
position: 3
minutes: 25
objectives:
  - Explain why flat networks are dangerous
  - Divide a network into zones with VLANs and subnets
  - Place public services in a DMZ
  - Explain the main ideas of zero trust
skills: [system-network-defense, firewall-configuration]
sources:
  - title: "NIST SP 800-207: Zero Trust Architecture"
    url: https://csrc.nist.gov/pubs/sp/800/207/final
  - title: "NIST SP 800-41 Rev. 1: Guidelines on Firewalls and Firewall Policy"
    url: https://csrc.nist.gov/pubs/sp/800/41/r1/final
---

## Why this matters

In a **flat network**, every device can talk to every other device. One infected laptop can then reach the file server, the database, the printers and the cameras. Ransomware spreads fastest in exactly these networks. **Segmentation** limits how far an attacker (or a worm) can get from the first foothold.

## Zones

A **zone** is a group of systems with similar trust and purpose. A small company might have:

| Zone | Example subnet | Contains |
| --- | --- | --- |
| Users | 10.10.10.0/24 | Staff laptops and desktops |
| Servers | 10.10.20.0/24 | File server, internal apps, databases |
| Management | 10.10.99.0/24 | Switch, router, hypervisor admin interfaces |
| Guests | 10.10.50.0/24 | Visitors' devices: internet only |
| IoT | 10.10.60.0/24 | Printers, cameras, smart TVs |
| DMZ | 10.10.70.0/24 | Public web server, mail gateway |

Each zone is usually a separate **VLAN** (a virtual LAN on the same switches) with its own **subnet**. Traffic between zones must pass through a router or firewall, where rules decide what's allowed. Without those rules, VLANs alone separate broadcast traffic but not access.

## Rules between zones

Write rules as a **matrix**: from which zone to which zone, which service. For example:

- Users → Servers: HTTPS (443) to the intranet, SMB (445) to the file server only.
- Users → Management: nothing. Admins use a dedicated admin workstation or VPN.
- Guests → anything internal: nothing; internet only.
- IoT → anything: only what the device needs (for example printers receive print jobs, cameras send to the recorder).
- Internet → DMZ: HTTPS to the web server. Internet → other internal zones: nothing.
- DMZ → Servers: only the specific database port the web app needs, from the web server only.

## The DMZ

A **demilitarised zone (DMZ)** holds systems that must be reachable from the internet. They're the most likely to be attacked, so they sit between the internet and the internal network: if the web server is compromised, the attacker is in the DMZ, not on the staff network. A common mistake is allowing "DMZ → internal: any", which removes the point of the DMZ.

## Micro-segmentation

Segmentation can go finer: rules per server or per application, often enforced by host firewalls, cloud **security groups** or container network policies. A web server may talk to its own database, but not to other databases in the same subnet.

## Zero trust

Traditional networks trusted anything **inside** the perimeter. **Zero trust** (described in NIST SP 800-207) drops that assumption:

- **Never trust by location:** being on the office network doesn't grant access.
- **Verify every request:** strong identity (with multi-factor authentication), device health and context decide access to each resource.
- **Least privilege:** access to specific applications, not whole networks.
- **Assume breach:** design and monitor as if an attacker is already inside.

Zero trust is a direction, not a product. Segmentation, strong authentication and monitoring are steps along it.

## Common mistakes

- **VLANs without filtering** between them.
- **"Any-any" rules** added to fix a problem and never removed.
- **Management interfaces in the user zone.**
- **IoT devices on the same network as finance laptops.**

## Try it

A clinic has reception PCs, doctors' laptops, a patient-records server, Wi-Fi for patients, network cameras and a public booking website. Propose zones and three key rules.

Possible answer: zones for staff devices, servers (records), management, guest Wi-Fi, cameras (IoT) and a DMZ for the booking website. Rules: guest Wi-Fi → internet only; staff → records server only on the application's HTTPS port; DMZ booking site → records server only on the one API or database port it needs (or better, no direct access and a separate booking database); cameras → recorder only.

## Summary

- Flat networks let attackers and worms spread freely.
- Group systems into zones (VLANs and subnets) and filter traffic between them with a rule matrix.
- Public services belong in a DMZ with tightly limited access inwards.
- Zero trust: verify each request, least privilege, assume breach.

## Key terms

- **Segmentation:** Dividing a network into zones with controlled traffic between them.
- **VLAN:** A virtual LAN separating traffic on shared switches.
- **DMZ:** A zone for internet-facing systems.
- **Micro-segmentation:** Fine-grained rules per workload.
- **Zero trust:** A security model that grants access per request based on identity and context, not network location.
