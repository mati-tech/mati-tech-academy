---
title: IPv6 basics
module: 3
position: 4
minutes: 25
objectives:
  - Explain why IPv6 exists
  - Read IPv6 addresses and shorten or expand them correctly
  - Recognise global, link-local, unique local, loopback and multicast addresses
  - Explain the /64 prefix and automatic address configuration
skills: [ip-addressing-subnetting]
sources:
  - title: "RFC 8200: Internet Protocol, Version 6 (IPv6) Specification"
    url: https://www.rfc-editor.org/rfc/rfc8200
  - title: "RFC 4291: IP Version 6 Addressing Architecture"
    url: https://www.rfc-editor.org/rfc/rfc4291
  - title: "RFC 5952: A Recommendation for IPv6 Address Text Representation"
    url: https://www.rfc-editor.org/rfc/rfc5952
---

## Why this matters

IPv4 has about 4.3 billion addresses (2³²), far fewer than the number of phones, computers and devices in the world. That's why most homes hide behind one shared public address (NAT, module 4). **IPv6** solves the shortage for good, and a large share of internet traffic already uses it: your phone very likely has an IPv6 address right now. Cloud platforms and mobile networks expect engineers to read it.

## The format

An **IPv6 address** is 128 bits, written as **eight groups of four hexadecimal digits**, separated by colons:

```text
2001:0db8:0000:0000:0000:ff00:0042:8329
```

Hexadecimal digits are 0–9 and a–f; each group is 16 bits.

## Shortening addresses

Full addresses are long, so there are two rules for writing them shorter:

1. **Drop leading zeros** in each group: `0db8` → `db8`, `0042` → `42`, `0000` → `0`.
2. **Replace one run of consecutive all-zero groups with `::`**, but only **once** in an address (otherwise you couldn't tell how many groups each `::` replaced).

```text
2001:0db8:0000:0000:0000:ff00:0042:8329
2001:db8:0:0:0:ff00:42:8329          (rule 1)
2001:db8::ff00:42:8329               (rule 2)
```

The standard recommendation (RFC 5952) adds: use `::` for the **longest** run of zero groups (the leftmost if there's a tie), don't use it for a **single** zero group, and write letters in **lowercase**.

| Full | Shortest correct form |
| --- | --- |
| `2001:0db8:0000:0001:0000:0000:0000:0001` | `2001:db8:0:1::1` |
| `fe80:0000:0000:0000:0202:b3ff:fe1e:8329` | `fe80::202:b3ff:fe1e:8329` |
| `0000:0000:0000:0000:0000:0000:0000:0001` | `::1` |

To **expand** an address, do the reverse: count the groups you can see, and the `::` stands for as many `0000` groups as are needed to make eight.

```python
import ipaddress

full = ipaddress.ip_address("2001:0db8:0000:0001:0000:0000:0000:0001")
print(full)            # 2001:db8:0:1::1
print(full.exploded)   # 2001:0db8:0000:0001:0000:0000:0000:0001
```

## Prefixes and the /64

IPv6 uses CIDR prefixes just like IPv4. A standard LAN subnet is a **/64**:

```text
2001:db8:acad:10::/64
\____ network (64 bits) ____/ \__ interface ID (64 bits) __/
```

- The first 64 bits identify the network; the last 64 bits (the **interface ID**) identify the device.
- A single /64 contains 2⁶⁴ addresses, so you never run out of host addresses, and you don't calculate host ranges as in IPv4.
- Providers typically give a home or organisation a larger block (for example a /56 or /48), which contains many /64 subnets.

## Address types

| Type | Prefix | Like in IPv4 | Use |
| --- | --- | --- | --- |
| **Global unicast** | `2000::/3` (starts with 2 or 3) | Public address | Reachable on the internet |
| **Link-local** | `fe80::/10` | `169.254.x.x`, but always present | Works only on the local link; every IPv6 interface has one |
| **Unique local** | `fc00::/7` (in practice `fd…`) | Private (RFC 1918) addresses | Inside an organisation |
| **Loopback** | `::1` | `127.0.0.1` | The computer itself |
| **Multicast** | `ff00::/8` | (replaces broadcast) | One-to-many messages |
| **Documentation** | `2001:db8::/32` | `203.0.113.0/24` etc. | Examples in books and courses only |

IPv6 has **no broadcast**: tasks that used broadcasts use multicast instead. ARP is replaced by **Neighbor Discovery**, which uses ICMPv6 messages.

## Getting an address automatically

IPv6 devices can configure themselves:

- **SLAAC** (stateless address autoconfiguration): the router announces the network's /64 prefix in **router advertisements**, and each device builds its own address from that prefix plus an interface ID it generates (often random, for privacy).
- **DHCPv6** can also hand out addresses and settings where an administrator wants more control.

That's why a device typically has **several** IPv6 addresses at once: a link-local `fe80::` address, one or more global addresses, and sometimes temporary privacy addresses.

## IPv4 and IPv6 together

Most networks run both at the same time (**dual stack**): if a website has an IPv6 address and your connection supports it, your device usually prefers IPv6; otherwise it uses IPv4. In URLs, an IPv6 address goes in square brackets: `http://[2001:db8::1]:8080/`.

## Try it

1. Run `ipconfig` (Windows), `ifconfig` (macOS) or `ip -6 addr` (Linux). Which IPv6 addresses do you have? Which is link-local?
2. Shorten `2001:0db8:0000:0000:0001:0000:0000:0001`.
3. Expand `fd00:1::2` to its full form.

Answers: 2) `2001:db8::1:0:0:1` (two equal runs of zeros: shorten the leftmost); 3) `fd00:0001:0000:0000:0000:0000:0000:0002`.

## Summary

- IPv6 addresses are 128 bits: eight groups of four hex digits.
- Drop leading zeros and replace one longest run of zero groups with `::` (once only).
- LAN subnets are /64: 64 bits of network, 64 bits of interface ID.
- Global unicast (2000::/3), link-local (fe80::/10), unique local (fd…), loopback (::1), multicast (ff00::/8); no broadcast.
- Devices configure themselves with SLAAC or get settings from DHCPv6; networks usually run IPv4 and IPv6 side by side.

## Key terms

- **IPv6:** The 128-bit version of the Internet Protocol.
- **Hexadecimal:** Base-16 numbers using the digits 0–9 and a–f.
- **Link-local address:** An fe80:: address that works only on the local network segment.
- **Interface ID:** The last 64 bits of an IPv6 address, identifying the device.
- **SLAAC:** Automatic IPv6 address configuration from router advertisements.
- **Dual stack:** Running IPv4 and IPv6 at the same time.
