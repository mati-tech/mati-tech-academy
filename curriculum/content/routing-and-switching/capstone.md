---
title: "Capstone: build an enterprise network"
kind: capstone
submit: [link, text]
points: 100
minutes: 1200
---

## The brief

Design, build and operate the network for a fictional organisation with a headquarters and two branches (for example a hospital group, a university with satellite campuses or a retail chain). Build it in containerlab with FRRouting and Linux hosts, in Cisco CML/GNS3, or in Packet Tracer; keep everything in a Git repository so it can be rebuilt.

## Requirements

**Design (15 points)**

- Requirements, topology diagram, hierarchical IPv4 VLSM plan and IPv6 /48 plan, VLAN table, naming conventions.

**Switching (20 points)**

- Access and distribution/collapsed-core switches at HQ with VLANs for at least staff, voice, guests, servers and management.
- Trunks with pruned VLANs and unused native VLAN, Rapid PVST+ (or MSTP) with planned roots, LACP uplinks, HSRP/VRRP gateways aligned with STP.
- Switch security: port security, DHCP snooping, DAI, BPDU Guard (802.1X optional with FreeRADIUS).

**Routing (25 points)**

- Inter-VLAN routing with SVIs, OSPF (with a sensible area design) across HQ and branches, IPv6 with OSPFv3 or static routes.
- An internet edge with eBGP to two simulated ISPs, filtered advertisements and a preferred primary path.
- PAT at the edge, guest isolation with ACLs, DHCP for all user VLANs.

**Operations (20 points)**

- SSH-only management with AAA or local users, management ACLs, NTP, syslog and SNMPv3 to a monitoring tool (LibreNMS, Zabbix or Prometheus).
- Automated configuration backups to Git and one Python script that checks compliance or reports interface and neighbour health across all devices.

**Proof (20 points)**

- Test plan and results: connectivity between all VLANs and sites as intended, blocked flows that should be blocked, failover tests (uplink, distribution switch, ISP) with measured convergence.
- Three injected faults with troubleshooting logs.

## What to hand in

A link to the repository (topology, configurations, scripts, diagrams) and a text summary with the design rationale, test results and what you would change for a real deployment.

## How it's graded

| Criterion | Points |
| --- | --- |
| Design and addressing | 15 |
| Switching and layer 2 security | 20 |
| Routing, edge and services | 25 |
| Management, monitoring and automation | 20 |
| Testing, failover and troubleshooting evidence | 20 |
