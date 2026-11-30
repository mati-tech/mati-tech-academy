---
title: Subnetting
module: 3
position: 3
minutes: 45
objectives:
  - Explain why networks are divided into subnets
  - Calculate the mask, network address, broadcast address and host range for any prefix from /24 to /30
  - Find which subnet an address belongs to
  - Plan subnets of different sizes for an organisation (VLSM)
skills: [ip-addressing-subnetting]
sources:
  - title: "RFC 4632: Classless Inter-domain Routing (CIDR)"
    url: https://www.rfc-editor.org/rfc/rfc4632
  - title: "Python docs: ipaddress module (to check your answers)"
    url: https://docs.python.org/3/library/ipaddress.html
---

## Why this matters

One flat network for a whole organisation is slow, hard to secure and wasteful with addresses. **Subnetting** divides a network into smaller ones: one for staff, one for guests' Wi-Fi, one for servers, one for cameras. It's a core skill for network administrators, cloud engineers (cloud networks are planned in exactly the same way) and every networking exam. It looks like maths, but it's a short method you can learn with practice.

## Why subnet?

- **Fewer broadcasts per network:** ARP and other broadcasts reach only one subnet, not every device.
- **Security:** traffic between subnets passes a router or firewall, where it can be filtered: guests can't reach the accounting servers.
- **Organisation:** addresses show where a device is ("10.1.20.x is the second floor").
- **Efficient use of addresses:** each subnet gets the size it needs.

## Borrowing bits

Subnetting moves the split between the network and host parts to the **right**: you **borrow** host bits to make more networks, each with fewer hosts.

Start with `192.168.10.0/24` (8 host bits). Borrow 2 bits, giving `/26`:

- 2 borrowed bits make **2² = 4 subnets**.
- 6 host bits remain, giving **2⁶ − 2 = 62 hosts** per subnet.

## The /24 to /30 table

Everything in the last octet:

| Prefix | Mask (last octet) | Block size | Subnets in a /24 | Usable hosts each |
| --- | --- | --- | --- | --- |
| /24 | .0 | 256 | 1 | 254 |
| /25 | .128 | 128 | 2 | 126 |
| /26 | .192 | 64 | 4 | 62 |
| /27 | .224 | 32 | 8 | 30 |
| /28 | .240 | 16 | 16 | 14 |
| /29 | .248 | 8 | 32 | 6 |
| /30 | .252 | 4 | 64 | 2 |

The **block size** is 256 minus the mask's last octet. Subnets start at multiples of the block size: for /26, at .0, .64, .128 and .192.

## The method: which subnet is this address in?

**Example: `192.168.10.77/26`.**

1. **Block size:** /26 → mask .192 → 256 − 192 = **64**.
2. **Subnets start at** 0, 64, 128, 192. The largest one not bigger than 77 is **64**.
3. **Network address:** `192.168.10.64`.
4. **Broadcast:** the next subnet starts at 128, so broadcast is 128 − 1 = **`192.168.10.127`**.
5. **Usable hosts:** one after the network to one before the broadcast: **`192.168.10.65` – `192.168.10.126`** (62 hosts).

The four /26 subnets of `192.168.10.0/24`:

| Subnet | Network | Usable hosts | Broadcast |
| --- | --- | --- | --- |
| 1 | 192.168.10.0/26 | .1 – .62 | .63 |
| 2 | 192.168.10.64/26 | .65 – .126 | .127 |
| 3 | 192.168.10.128/26 | .129 – .190 | .191 |
| 4 | 192.168.10.192/26 | .193 – .254 | .255 |

### Another example: `172.20.33.9/27`

Block size 256 − 224 = 32. Subnets at 0, 32, 64… 9 falls in the 0 block. Network `172.20.33.0`, broadcast `172.20.33.31`, hosts `.1` – `.30`.

### When the split isn't in the last octet

**Example: `10.4.17.200/20`.** /20 = 8 + 8 + 4 bits, so the split is in the **third** octet: mask `255.255.240.0`, block size 256 − 240 = **16** in the third octet. Blocks start at 0, 16, 32… 17 falls in the **16** block.

- Network `10.4.16.0`; the next block starts at `10.4.32.0`, so broadcast `10.4.31.255`.
- Hosts `10.4.16.1` – `10.4.31.254`: 2¹² − 2 = 4,094 hosts.

## Planning subnets: VLSM

Real organisations need subnets of different sizes. **VLSM** (variable-length subnet masking) means giving each subnet only the size it needs. Method:

1. List the needs, **largest first**.
2. For each, pick the smallest block that fits (hosts needed + 2 for network and broadcast, rounded up to a power of two).
3. Allocate them one after another, each starting on a multiple of its block size.

**Example:** split `192.168.50.0/24` for: staff (100 hosts), guest Wi-Fi (50), servers (25), and a router-to-router link (2).

| Need | Hosts | Smallest fit | Subnet | Usable range | Broadcast |
| --- | --- | --- | --- | --- | --- |
| Staff | 100 | /25 (126) | 192.168.50.0/25 | .1 – .126 | .127 |
| Guests | 50 | /26 (62) | 192.168.50.128/26 | .129 – .190 | .191 |
| Servers | 25 | /27 (30) | 192.168.50.192/27 | .193 – .222 | .223 |
| Link | 2 | /30 (2) | 192.168.50.224/30 | .225 – .226 | .227 |

Addresses `192.168.50.228` – `.255` remain free for growth.

> [!TIP]
> Check your answers with Python's `ipaddress` module (from the Python course): `ipaddress.ip_interface("192.168.10.77/26").network` gives `192.168.10.64/26`. Use it to check, not instead of learning the method: exams and job interviews expect you to do it by hand.

```python
import ipaddress

host = ipaddress.ip_interface("192.168.10.77/26")
net = host.network
print(net, net.netmask, net.broadcast_address)
hosts = list(net.hosts())
print(hosts[0], "-", hosts[-1], f"({len(hosts)} hosts)")
```

```text
192.168.10.64/26 255.255.255.192 192.168.10.127
192.168.10.65 - 192.168.10.126 (62 hosts)
```

## Try it

For each address, find the network address, broadcast address and usable range:

1. `192.168.5.130/26`
2. `192.168.100.14/30`
3. `10.0.0.200/25`

Answers: 1) network `.128`, broadcast `.191`, hosts `.129`–`.190`; 2) network `.12`, broadcast `.15`, hosts `.13`–`.14`; 3) network `10.0.0.128`, broadcast `10.0.0.255`, hosts `.129`–`.254`.

## Summary

- Subnetting borrows host bits to create more, smaller networks.
- Subnets = 2^(borrowed bits); usable hosts = 2^(host bits) − 2.
- Block size = 256 − the mask's interesting octet; subnets start at multiples of it.
- Network = the block start; broadcast = the next block start − 1; hosts lie between.
- VLSM: allocate the largest needs first, each with the smallest block that fits.

## Key terms

- **Subnet:** A smaller network created by dividing a larger one.
- **Borrowing bits:** Moving bits from the host part to the network part to create subnets.
- **Block size:** The number of addresses in each subnet.
- **VLSM:** Using subnets of different sizes within one address range.
