---
title: IPv6 routing
module: 4
position: 3
minutes: 25
objectives:
  - Configure IPv6 addresses, SLAAC and DHCPv6
  - Configure static IPv6 and OSPFv3 routes
  - Troubleshoot dual-stack networks
skills: [ip-routing, network-troubleshooting]
sources:
  - title: "RFC 4861: Neighbor Discovery for IPv6"
    url: https://www.rfc-editor.org/rfc/rfc4861
  - title: "RFC 5340: OSPF for IPv6"
    url: https://www.rfc-editor.org/rfc/rfc5340
  - title: "Google IPv6 statistics"
    url: https://www.google.com/intl/en/ipv6/statistics.html
---

## Why this matters

Around half of Google's users now reach it over IPv6, mobile networks run largely on IPv6, and cloud providers charge for public IPv4 addresses. Networks you build will be **dual-stack** (IPv4 and IPv6 together), so routers and switches need IPv6 configured and secured as carefully as IPv4.

## Quick reminder

- 128-bit addresses, written in hex: `2001:db8:10:20::1/64`. Subnets for LANs are always **/64**.
- **Link-local** addresses (`fe80::/10`) exist on every interface and are used for neighbour discovery and as routing next hops.
- **Global unicast** (2000::/3) is routable; **unique local** (fd00::/8) is the private equivalent.
- No broadcast; **NDP** (Neighbor Discovery, ICMPv6) replaces ARP and announces routers.
- No NAT needed: enough addresses for everything; firewalls provide security.

## Address plan

An organisation typically receives a /48 (65,536 /64 subnets). Encode site and VLAN in the 16 subnet bits: `2001:db8:abcd:<site><vlan>::/64`, for example site 1 VLAN 10 → `2001:db8:abcd:110::/64`.

## Router configuration

```text
ipv6 unicast-routing
interface vlan 10
 ipv6 address 2001:db8:abcd:110::1/64
 ipv6 nd other-config-flag          ! hosts get DNS etc. from DHCPv6 (stateless)
 ipv6 dhcp relay destination 2001:db8:abcd:1::53
interface gi0/1
 ipv6 address 2001:db8:abcd:ff00::1/127   ! point-to-point link (or link-local only)
```

How hosts get addresses:

| Method | Router Advertisement flags | Notes |
| --- | --- | --- |
| **SLAAC** | A (autonomous) | Hosts build their own address from the prefix; Android supports only this |
| **SLAAC + stateless DHCPv6** | A + O (other config) | DNS and options from DHCPv6 |
| **Stateful DHCPv6** | M (managed) | Server assigns addresses (still needs RAs for the gateway) |

Hosts always learn the **default gateway from Router Advertisements**, not DHCPv6.

## Routing

```text
ipv6 route 2001:db8:abcd:200::/56 2001:db8:abcd:ff00::2      ! static
ipv6 route ::/0 gi0/0 fe80::1                                  ! default via link-local next hop (needs interface)

router ospfv3 1
 router-id 1.1.1.1
interface gi0/1
 ospfv3 1 ipv6 area 0
interface vlan 10
 ospfv3 1 ipv6 area 0
```

OSPFv3 works like OSPFv2 (areas, costs, SPF) but runs over link-local addresses and still uses a 32-bit router ID. BGP carries IPv6 in `address-family ipv6 unicast`. Verify with `show ipv6 route`, `show ipv6 interface brief`, `show ospfv3 neighbor`, `show ipv6 neighbors`.

## Security notes

- Block **rogue Router Advertisements** with **RA Guard** on access switches, and use **DHCPv6 Guard**.
- Firewall ACLs must cover IPv6 too (`ipv6 access-list`); allow essential ICMPv6 (NDP, Packet Too Big) or things break.
- A network "without IPv6" may still have hosts using it via link-local or tunnels; plan it rather than ignore it.

## Common mistakes

- **Forgetting `ipv6 unicast-routing`**, so the router doesn't send RAs or route.
- **Subnets other than /64** on LANs, which breaks SLAAC.
- **Blocking all ICMPv6**, which breaks neighbour discovery and path MTU discovery.
- **IPv4-only firewall rules** on a dual-stack network.

## Try it

Hosts in a new VLAN get IPv6 addresses from SLAAC but can't resolve names over IPv6. What's missing?

Possible answer: DNS server information: either set the O flag and provide stateless DHCPv6 (via relay to a DHCPv6 server) or advertise RDNSS in Router Advertisements (`ipv6 nd ra dns server`, where supported). Also confirm the IPv4 DNS isn't the only option configured.

## Summary

- IPv6 uses /64 LANs, link-local next hops, NDP and Router Advertisements; plan a /48 by site and VLAN.
- Hosts use SLAAC, stateless or stateful DHCPv6, and always learn the gateway from RAs.
- Route with static routes, OSPFv3 and BGP; secure with RA Guard, DHCPv6 Guard and IPv6 ACLs.

## Key terms

- **Dual-stack:** Running IPv4 and IPv6 together.
- **SLAAC:** Stateless address autoconfiguration.
- **Router Advertisement:** NDP message announcing gateways and prefixes.
- **Link-local address:** fe80:: address valid only on one link.
- **OSPFv3:** OSPF for IPv6.
