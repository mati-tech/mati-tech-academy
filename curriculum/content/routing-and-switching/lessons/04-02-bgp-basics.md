---
title: BGP basics
module: 4
position: 2
minutes: 30
objectives:
  - Explain why the internet uses BGP
  - Configure eBGP peering and advertise prefixes
  - Describe path selection and filtering basics
skills: [ip-routing]
sources:
  - title: "RFC 4271: A Border Gateway Protocol 4 (BGP-4)"
    url: https://www.rfc-editor.org/rfc/rfc4271
  - title: "FRRouting: BGP"
    url: https://docs.frrouting.org/en/latest/bgp.html
  - title: "MANRS: Mutually Agreed Norms for Routing Security"
    url: https://www.manrs.org/
---

## Why this matters

BGP (Border Gateway Protocol) holds the internet together: about 75,000 networks (**autonomous systems**) exchange over a million IPv4 and IPv6 routes with it. Enterprises use it to connect to two ISPs, to cloud providers (AWS Direct Connect, Azure ExpressRoute), in SD-WAN and in data centre fabrics. Misconfigured BGP has taken whole countries offline.

## Key ideas

- **Autonomous system (AS):** a network under one administration with its own routing policy, identified by an **ASN** (public, or private 64512–65534 and 4200000000–4294967294).
- **eBGP:** between different ASes (AD 20). **iBGP:** within one AS (AD 200).
- **Path vector:** routes carry the list of ASes they've crossed (**AS_PATH**), which prevents loops (a router rejects a route containing its own ASN).
- **TCP port 179:** neighbours ("peers") are configured explicitly; nothing is discovered automatically.
- **Policy over speed:** BGP lets you choose which routes to accept and advertise and which paths to prefer, based on business relationships, not just shortest paths.

## Configuring eBGP

An enterprise (AS 65010) with public prefix 198.51.100.0/24 connects to an ISP (AS 64500):

```text
router bgp 65010
 bgp router-id 10.255.255.1
 neighbor 203.0.113.1 remote-as 64500
 neighbor 203.0.113.1 description ISP-A
 neighbor 203.0.113.1 password <shared-secret>
 address-family ipv4 unicast
  network 198.51.100.0 mask 255.255.255.0     ! must exactly match a route in the table
  neighbor 203.0.113.1 prefix-list OUR-PREFIXES out
  neighbor 203.0.113.1 prefix-list DEFAULT-ONLY in
!
ip prefix-list OUR-PREFIXES permit 198.51.100.0/24
ip prefix-list DEFAULT-ONLY permit 0.0.0.0/0
ip route 198.51.100.0 255.255.255.0 null0     ! anchor so the network statement has a match
```

FRR uses the same structure in `vtysh`; with FRR, eBGP sessions require explicit policies by default (`bgp ebgp-requires-policy`), a good safety feature.

**Always filter outbound**: advertise only your own prefixes. Leaking routes you learned from one ISP to another can make you a transit for internet traffic (a **route leak**).

## Verification

```text
show ip bgp summary          ! neighbours: state/prefixes received (a number = Established)
show ip bgp                  ! BGP table: best path marked >
show ip bgp neighbors 203.0.113.1 advertised-routes
```

States: Idle → Connect → Active → OpenSent → OpenConfirm → **Established**. Stuck in Active usually means TCP 179 can't connect (wrong IP, ACL, no route to the peer).

## Path selection (simplified)

When several paths exist for a prefix, BGP compares in order:

1. Highest **weight** (Cisco, local to the router)
2. Highest **LOCAL_PREF** (within your AS: which exit to use; default 100)
3. Locally originated
4. Shortest **AS_PATH**
5. Lowest origin type
6. Lowest **MED** (a hint from a neighbouring AS on which entry to use)
7. eBGP over iBGP
8. Lowest IGP cost to the next hop
9. Oldest path / lowest router ID

Dual-ISP example: set LOCAL_PREF 200 on routes from the primary ISP to send outbound traffic there; **AS-path prepending** (adding your ASN several times) on advertisements to the backup ISP to make inbound traffic prefer the primary.

## Routing security

- **RPKI** and **ROAs**: sign which AS may originate your prefixes; validate routes you receive (drop RPKI-invalid).
- Prefix limits (`maximum-prefix`), TTL security, MD5/TCP-AO passwords, IRR-based filters.
- MANRS lists the practices networks should follow.

## Common mistakes

- **No outbound filter**, leaking the internet table.
- **network statement without an exact matching route**, so nothing is advertised.
- **Forgetting the ISP must also configure the session** (and accept your prefixes).
- **iBGP without full mesh or route reflectors**, leaving routes unpropagated.

## Try it

A BGP session to an ISP shows state "Active" for an hour. List what you check.

Possible answer: Reachability of the neighbour IP (ping from the right source interface), correct neighbour IP and remote-as on both sides, ACLs or firewalls blocking TCP 179, matching passwords, eBGP multihop needed if peering via loopbacks, and whether the ISP has configured its side.

## Summary

- BGP connects autonomous systems using path-vector routing over TCP 179, with explicitly configured peers.
- Advertise only your prefixes and accept only what you expect; verify with show ip bgp summary.
- Path selection uses attributes such as LOCAL_PREF, AS_PATH and MED; secure routing with filters and RPKI.

## Key terms

- **Autonomous system (ASN):** A network with its own routing policy and number.
- **eBGP / iBGP:** BGP between and within ASes.
- **AS_PATH:** The ASes a route has crossed.
- **LOCAL_PREF:** Attribute choosing the exit from your AS.
- **RPKI:** Cryptographic validation of route origins.
