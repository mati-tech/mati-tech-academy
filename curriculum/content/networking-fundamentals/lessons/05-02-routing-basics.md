---
title: Routing basics
module: 5
position: 2
minutes: 25
objectives:
  - Explain how a router forwards a packet using its routing table
  - Read a routing table and apply the longest prefix match rule
  - Compare connected, static, default and dynamic routes
skills: [switching-routing]
sources:
  - title: "Wikipedia: Routing table"
    url: https://en.wikipedia.org/wiki/Routing_table
  - title: "Wikipedia: Longest prefix match"
    url: https://en.wikipedia.org/wiki/Longest_prefix_match
  - title: "RFC 4632: Classless Inter-domain Routing (CIDR)"
    url: https://www.rfc-editor.org/rfc/rfc4632
---

## Why this matters

Routers are what make the internet a network of networks: each one decides, packet by packet, where to send traffic next. Even your laptop has a routing table. Reading routes is essential for connecting offices, setting up cloud networks and VPNs, and fixing "I can reach this network but not that one" problems.

## What a router does with a packet

For every packet it receives, a router:

1. Looks at the **destination IP address**.
2. Finds the best matching entry in its **routing table**.
3. Sends the packet out of that entry's interface, towards the **next hop** (the next router), building a new frame for that link (lesson 2 of module 2).
4. Decreases the packet's **TTL** (time to live) by one. If it reaches 0, the packet is dropped and an ICMP "time exceeded" message is sent back. This stops packets looping forever, and traceroute (next lesson) uses it.

If no entry matches and there's no default route, the router drops the packet and reports "destination unreachable".

## The routing table

Each entry says: "to reach **this network**, send the packet **via this next hop**, out of **this interface**".

| Destination | Next hop | Interface | Type |
| --- | --- | --- | --- |
| `192.168.1.0/24` | (directly connected) | LAN | Connected |
| `10.10.0.0/16` | `192.168.1.254` | LAN | Static |
| `10.10.5.0/24` | `192.168.1.253` | LAN | Static |
| `0.0.0.0/0` | `198.51.100.1` | WAN | Default |

### Longest prefix match

A destination can match several entries. The router chooses the **most specific** one: the entry with the **longest prefix** (the biggest number after the slash).

| Destination address | Matching entries | Chosen | Sent via |
| --- | --- | --- | --- |
| `192.168.1.50` | `/24` connected, `/0` default | `192.168.1.0/24` | Delivered directly on the LAN |
| `10.10.7.9` | `10.10.0.0/16`, `/0` | `10.10.0.0/16` | `192.168.1.254` |
| `10.10.5.20` | `10.10.5.0/24`, `10.10.0.0/16`, `/0` | `10.10.5.0/24` (longest) | `192.168.1.253` |
| `203.0.113.10` | only `/0` | Default route | `198.51.100.1` (the provider) |

The **default route** `0.0.0.0/0` (or `::/0` in IPv6) matches every address, so it's the last resort: "anything I don't know, send to the provider". A host's **default gateway** is exactly this: its default route.

## Where routes come from

| Type | How it gets there | Good for |
| --- | --- | --- |
| **Connected** | Automatically, for networks the router has an interface in | Always present |
| **Static** | Typed in by an administrator | Small networks, a default route to the provider, fixed paths |
| **Dynamic** | Learned from other routers through a **routing protocol** | Networks that are large or change, where paths should adapt when a link fails |

Common dynamic routing protocols:

- **OSPF:** used inside organisations; routers share a map of the network and calculate the shortest paths.
- **BGP:** the protocol that connects the internet's providers and large networks to each other; it decides the routes between them.

## Your computer's routing table

Hosts have routing tables too:

| System | Command |
| --- | --- |
| Windows | `route print` |
| macOS | `netstat -rn` |
| Linux | `ip route` |

A typical Linux output:

```text
default via 192.168.1.1 dev wlan0 proto dhcp metric 600
192.168.1.0/24 dev wlan0 proto kernel scope link src 192.168.1.20 metric 600
```

Read it as: "send everything (`default`) to `192.168.1.1` through the Wi-Fi interface `wlan0`; the network `192.168.1.0/24` is directly connected." When a VPN is connected, you'll see extra routes appear for the networks it reaches.

> [!TIP]
> Routing has to work in **both directions**. A packet can reach a server while the reply has no route back, and the connection still fails. When connecting two networks, check the routes on both sides.

## Try it

A router has these routes: `172.16.0.0/16` via `10.0.0.2`; `172.16.8.0/22` via `10.0.0.3`; `0.0.0.0/0` via `10.0.0.1`. Where does it send packets for `172.16.9.4`, `172.16.20.1` and `8.8.8.8`?

Answers: `172.16.9.4` is inside `172.16.8.0/22` (`.8.0` to `.11.255`), the longest match, so via `10.0.0.3`; `172.16.20.1` only matches the `/16`, so via `10.0.0.2`; `8.8.8.8` only matches the default, so via `10.0.0.1`.

## Summary

- Routers forward packets by destination IP address, using their routing table, and decrease the TTL at each hop.
- The most specific match wins (longest prefix); `0.0.0.0/0` is the default route.
- Routes are connected, static or dynamic (learned with protocols such as OSPF and BGP).
- Hosts have routing tables too: `route print`, `netstat -rn`, `ip route`.
- Routing must work in both directions.

## Key terms

- **Routing table:** A list of destination networks and where to send packets for each.
- **Next hop:** The next router on the path to a destination.
- **Longest prefix match:** Choosing the most specific matching route.
- **Default route:** The route used when nothing more specific matches, 0.0.0.0/0.
- **Static route:** A route configured by hand.
- **Dynamic routing:** Routes learned automatically from other routers.
