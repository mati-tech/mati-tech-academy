---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Design and troubleshoot a small enterprise network
  - Show the course outcomes in a final quiz
skills: [lan-switching, ip-routing, network-device-operations, network-troubleshooting]
sources:
  - title: "Cisco CCNA 200-301 exam topics"
    url: https://learningnetwork.cisco.com/s/ccna-exam-topics
  - title: "containerlab"
    url: https://containerlab.dev/
---

## You've reached the end

You can now configure and run enterprise networks: work in device CLIs, plan addressing with VLSM, build switched networks with VLANs, trunks, spanning tree and EtherChannel, add gateway redundancy, route with static routes, SVIs, OSPF, BGP and IPv6, secure with ACLs, NAT, switch security and wireless security, and troubleshoot, monitor and automate. The final quiz checks the ideas; the capstone asks you to build a whole network.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Explain hierarchical designs; configure and secure devices; build VLSM addressing plans |
| 2. Switching | Configure VLANs and trunks; control spanning tree; bundle links with LACP; add HSRP/VRRP |
| 3. Routing | Read routing tables; configure static and inter-VLAN routing; run single-area OSPF |
| 4. Larger networks | Design multi-area OSPF and fix adjacencies; peer with eBGP safely; route IPv6 |
| 5. Services and security | Write ACLs, NAT and DHCP; harden switches and 802.1X; design and secure Wi-Fi |
| 6. Operations | Troubleshoot layer by layer; monitor and automate with Python |

## A design to check yourself

A company has headquarters (300 users) and two branches (30 users each), with one ISP at each site and an internet-based VPN between sites. Sketch:

- **Addressing:** 10.1.0.0/16 HQ, 10.2.0.0/16 and 10.3.0.0/16 branches, VLANs for staff, voice, guests, management, with VLSM inside; an IPv6 /48 split by site.
- **HQ:** collapsed core pair with SVIs, HSRP/VRRP and STP root aligned; access switches with LACP uplinks, port security, DHCP snooping, DAI, 802.1X; WLAN with corporate and guest SSIDs.
- **Routing:** OSPF area 0 across HQ and VPN tunnels (branches as stub areas or a single area at this size); default routes originated at each internet edge; PAT at the edge, ACLs isolating guests.
- **Operations:** SNMPv3, syslog, NTP, nightly config backups, a troubleshooting runbook.

## Where to go next

- **Certifications:** Cisco CCNA, then CCNP Enterprise; Juniper JNCIA; vendor-neutral CompTIA Network+.
- **Courses here:** Network Security and Monitoring, Cloud Fundamentals and Cloud Architecture (cloud networking), Shell Scripting and Python for automation, Infrastructure as Code.
- **Practice:** build labs in containerlab with FRR or in Packet Tracer; read real-world postmortems of routing outages.

## Key terms

- **VLSM:** Variable-length subnet masking.
- **Rapid PVST+:** Per-VLAN rapid spanning tree.
- **HSRP / VRRP:** Gateway redundancy.
- **OSPF / BGP:** Interior and exterior routing protocols.
- **802.1X:** Port-based access control.
