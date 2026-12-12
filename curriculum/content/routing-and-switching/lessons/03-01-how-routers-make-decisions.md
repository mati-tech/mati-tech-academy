---
title: How routers make decisions
module: 3
position: 1
minutes: 25
objectives:
  - Read a routing table
  - Apply longest prefix match, administrative distance and metrics
  - Trace a packet's path hop by hop
skills: [ip-routing, switching-routing]
sources:
  - title: "Cisco: Route selection in Cisco routers"
    url: https://www.cisco.com/c/en/us/support/docs/ip/enhanced-interior-gateway-routing-protocol-eigrp/8651-21.html
  - title: "RFC 1812: Requirements for IP Version 4 Routers"
    url: https://www.rfc-editor.org/rfc/rfc1812
---

## Why this matters

Every routing problem comes down to one question: what does this router's table say to do with this destination? If you can read a routing table and apply three rules, you can predict any packet's path and find where it goes wrong.

## Reading a routing table

```text
R1# show ip route
Codes: C - connected, L - local, S - static, O - OSPF, B - BGP, * - candidate default

Gateway of last resort is 203.0.113.1 to network 0.0.0.0

S*    0.0.0.0/0 [1/0] via 203.0.113.1
      10.0.0.0/8 is variably subnetted
O        10.1.0.0/16 [110/20] via 10.255.0.2, 00:12:44, Gi0/1
O        10.1.20.0/24 [110/30] via 10.255.0.6, 00:12:44, Gi0/2
C        10.255.0.0/30 is directly connected, Gi0/1
L        10.255.0.1/32 is directly connected, Gi0/1
S        10.9.0.0/16 [1/0] via 10.255.0.6
```

Each entry: **source code**, **prefix/length**, **[administrative distance/metric]**, **next hop**, age, **exit interface**.

## Rule 1: longest prefix match

The router picks the **most specific** matching route (longest prefix), regardless of where it came from. For 10.1.20.5, both 10.1.0.0/16 and 10.1.20.0/24 match; /24 wins, so the packet goes via 10.255.0.6. For 10.1.5.5, only the /16 matches. For 8.8.8.8, only the default route 0.0.0.0/0 matches.

```python
import ipaddress

table = [
    ("0.0.0.0/0", "203.0.113.1 (default)"),
    ("10.1.0.0/16", "10.255.0.2"),
    ("10.1.20.0/24", "10.255.0.6"),
    ("10.9.0.0/16", "10.255.0.6"),
]
routes = [(ipaddress.ip_network(p), nh) for p, nh in table]

def lookup(dest):
    ip = ipaddress.ip_address(dest)
    matches = [(net, nh) for net, nh in routes if ip in net]
    net, nh = max(matches, key=lambda m: m[0].prefixlen)
    return net, nh

for d in ["10.1.20.5", "10.1.5.5", "10.9.3.3", "8.8.8.8"]:
    net, nh = lookup(d)
    print(f"{d:10} -> {str(net):13} next hop {nh}")
```

```text
10.1.20.5  -> 10.1.20.0/24  next hop 10.255.0.6
10.1.5.5   -> 10.1.0.0/16   next hop 10.255.0.2
10.9.3.3   -> 10.9.0.0/16   next hop 10.255.0.6
8.8.8.8    -> 0.0.0.0/0     next hop 203.0.113.1 (default)
```

## Rule 2: administrative distance

When **different sources** offer the **same prefix**, the lowest **administrative distance** (trustworthiness) wins and goes into the table:

| Source | AD |
| --- | --- |
| Connected | 0 |
| Static | 1 |
| eBGP | 20 |
| EIGRP | 90 |
| OSPF | 110 |
| IS-IS | 115 |
| RIP | 120 |
| iBGP | 200 |

A static route to 10.5.0.0/16 (AD 1) beats an OSPF route to 10.5.0.0/16 (AD 110). A **floating static** with AD 250 is used only when the OSPF route disappears (backup).

## Rule 3: metric

Within one protocol, among routes to the same prefix, the lowest **metric** wins (OSPF cost, hop count for RIP). Equal metrics: **ECMP**, load-sharing across the paths.

## Forwarding, hop by hop

Each router decides independently. At every hop: match the destination, find the next hop, resolve its MAC (ARP), rewrite the layer 2 header, decrement TTL, forward. The IP addresses stay the same (except with NAT). The return path is decided separately and can differ (**asymmetric routing**). If no route matches and there's no default, the router drops the packet and sends ICMP "destination unreachable".

## Common mistakes

- **Thinking a lower AD beats a longer prefix**: prefix length is checked first; AD only compares identical prefixes.
- **Forgetting the return route**: ping fails because the far side has no route back.
- **Default routes pointing in circles** between two routers, creating loops (TTL expires).

## Try it

R1 has OSPF route 10.20.0.0/16 [110/50] via A and static route 10.20.30.0/24 [1/0] via B, plus a default via C. Where do packets go for 10.20.30.7, 10.20.1.1 and 172.16.0.1?

Possible answer: 10.20.30.7 → B (longest match /24); 10.20.1.1 → A (only the /16 matches); 172.16.0.1 → C (default route).

## Summary

- The routing table lists prefixes with AD/metric, next hop and interface.
- Longest prefix match first; AD compares the same prefix from different sources; metric compares routes within a protocol.
- Each hop decides independently; return paths need their own routes.

## Key terms

- **Longest prefix match:** The most specific route wins.
- **Administrative distance:** Trust ranking of route sources.
- **Metric:** A protocol's cost measure.
- **Gateway of last resort:** The default route.
- **ECMP:** Equal-cost multipath.
