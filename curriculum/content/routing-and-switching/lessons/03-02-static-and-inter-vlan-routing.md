---
title: Static and inter-VLAN routing
module: 3
position: 2
minutes: 30
objectives:
  - Configure static and default routes, including floating statics
  - Route between VLANs with router-on-a-stick and SVIs
  - Troubleshoot missing and asymmetric routes
skills: [ip-routing, lan-switching]
sources:
  - title: "Cisco: Configure inter-VLAN routing with Catalyst switches"
    url: https://www.cisco.com/c/en/us/support/docs/lan-switching/inter-vlan-routing/41860-howto-L3-intervlanrouting.html
  - title: "FRRouting: Static routing"
    url: https://docs.frrouting.org/en/latest/static.html
---

## Why this matters

Small networks, branch offices and internet edges often run on a handful of static routes. And every network with VLANs needs inter-VLAN routing. These are the first routing configurations you'll do in a real job.

## Static routes

```text
ip route 10.20.0.0 255.255.0.0 10.255.0.2              ! via next-hop IP
ip route 10.30.0.0 255.255.0.0 gi0/2 10.255.0.6        ! interface + next hop (best on Ethernet)
ip route 0.0.0.0 0.0.0.0 203.0.113.1                   ! default route to the ISP
ip route 0.0.0.0 0.0.0.0 198.51.100.1 250              ! floating static: backup ISP, AD 250
```

FRR (`vtysh`): `ip route 10.20.0.0/16 10.255.0.2`. Linux: `ip route add 10.20.0.0/16 via 10.255.0.2`.

**Pros:** simple, predictable, no protocol overhead. **Cons:** no automatic failover (unless tracked), every change by hand on every router, error-prone as networks grow. Use **IP SLA tracking** to remove a static route when a ping target stops responding.

Routes are needed **in both directions**: R1 needs a route to R2's LANs and R2 a route back.

## Inter-VLAN routing

Option 1, **router-on-a-stick**: one router interface trunked to the switch, with a **subinterface per VLAN**. Cheap; the single link is a bottleneck. Common in labs and small branches.

```text
interface gi0/0
 no shutdown
interface gi0/0.10
 encapsulation dot1Q 10
 ip address 10.1.10.1 255.255.255.0
interface gi0/0.20
 encapsulation dot1Q 20
 ip address 10.1.20.1 255.255.255.0
! the switch port to the router is a trunk allowing VLANs 10,20
```

Option 2, **layer 3 switch with SVIs** (switched virtual interfaces): routing in hardware at wire speed; the standard in campus networks.

```text
ip routing
interface vlan 10
 ip address 10.1.10.1 255.255.255.0
 ip helper-address 10.0.0.53     ! relay DHCP to a central server
interface vlan 20
 ip address 10.1.20.1 255.255.255.0
interface gi1/0/48
 no switchport                   ! routed port to the core or firewall
 ip address 10.255.0.5 255.255.255.252
ip route 0.0.0.0 0.0.0.0 10.255.0.6
```

An SVI comes up only if the VLAN exists and at least one port in it is up (or a trunk carries it).

## Troubleshooting routing

1. Is the destination in the table? `show ip route 10.20.5.5` (shows which route matches).
2. Is the next hop reachable (ARP, interface up)? `show ip interface brief`, `show arp`.
3. Is there a route back? Check the far end.
4. Traceroute: where does it stop? A loop shows the same hops repeating.
5. ACLs or firewalls blocking? Hosts with the wrong gateway or mask?

## Common mistakes

- **Forgetting `ip routing`** on a layer 3 switch.
- **Missing return routes.**
- **SVI down** because the VLAN has no active ports.
- **Hosts using the wrong default gateway.**

## Try it

PCs in VLAN 10 (10.1.10.0/24) can ping their gateway 10.1.10.1 on a layer 3 switch but not PCs in VLAN 20. List three likely causes.

Possible answer: `ip routing` not enabled; the VLAN 20 SVI is down (VLAN not created or no active ports) or has the wrong address; VLAN 20 PCs have the wrong default gateway or mask; an ACL on an SVI blocks the traffic; host firewalls block ping.

## Summary

- Static routes are simple and predictable but manual; floating statics and tracking add backup.
- Inter-VLAN routing uses router-on-a-stick subinterfaces or, typically, SVIs on layer 3 switches.
- Troubleshoot: route present, next hop reachable, return route, traceroute, ACLs and host settings.

## Key terms

- **Static route:** A manually configured route.
- **Default route:** 0.0.0.0/0, used when nothing more specific matches.
- **Router-on-a-stick:** Inter-VLAN routing over one trunk with subinterfaces.
- **SVI:** A VLAN interface on a layer 3 switch.
- **IP SLA tracking:** Removing routes when a probe fails.
