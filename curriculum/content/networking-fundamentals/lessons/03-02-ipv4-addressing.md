---
title: IPv4 addressing
module: 3
position: 2
minutes: 25
objectives:
  - Read an IPv4 address in dotted decimal and binary
  - Explain how a subnet mask or prefix length splits an address into network and host parts
  - Find the network address, broadcast address and usable host range of a /24, /16 or /8 network
  - Recognise private, loopback and other special addresses
skills: [ip-addressing-subnetting]
sources:
  - title: "RFC 791: Internet Protocol"
    url: https://www.rfc-editor.org/rfc/rfc791
  - title: "RFC 1918: Address Allocation for Private Internets"
    url: https://www.rfc-editor.org/rfc/rfc1918
  - title: "RFC 4632: Classless Inter-domain Routing (CIDR)"
    url: https://www.rfc-editor.org/rfc/rfc4632
---

## Why this matters

Every device on an IP network needs an address, a mask and a gateway, and most "connected but no internet" problems come down to one of them being wrong. Reading addresses fluently is also the basis for subnetting (the next lesson), firewall rules and cloud networking.

## The format

An **IPv4 address** is 32 bits, written as four numbers (**octets**) from 0 to 255, separated by dots:

```text
192.168.1.20
11000000.10101000.00000001.00010100
```

Each octet is 8 bits, so each number is from 0 to 255 (the binary from Computer Fundamentals: 192 = 128 + 64).

## Network part and host part

An IPv4 address has two parts:

- the **network** part: which network the device is on (like a street name);
- the **host** part: which device on that network (like a house number).

The **subnet mask** says where the split is. Its 1 bits mark the network part:

```text
Address  192.168.1.20    11000000.10101000.00000001.00010100
Mask     255.255.255.0   11111111.11111111.11111111.00000000
                         \______ network (24 bits) ______/\host/
```

The same mask is written shorter with **CIDR notation**: a slash and the number of network bits. `255.255.255.0` is `/24`, so the address is `192.168.1.20/24`.

| Prefix | Mask | Network part | Host bits |
| --- | --- | --- | --- |
| `/8` | `255.0.0.0` | First octet | 24 |
| `/16` | `255.255.0.0` | First two octets | 16 |
| `/24` | `255.255.255.0` | First three octets | 8 |

## Three special addresses in every network

Take the network `192.168.1.0/24`:

| Address | Role |
| --- | --- |
| `192.168.1.0` | **Network address**: host bits all 0. Names the network itself; not given to a device |
| `192.168.1.255` | **Broadcast address**: host bits all 1. Sent to every device on the network; not given to a device |
| `192.168.1.1` to `192.168.1.254` | **Usable host addresses**: 254 of them |

The number of usable hosts is **2^(host bits) − 2**: for `/24`, 2⁸ − 2 = 254.

By convention the router (default gateway) often gets the first usable address, `.1`, but any usable address works.

### Same network or not?

Two devices are on the same network if their network parts match. With `/24`, compare the first three octets:

- `192.168.1.20/24` and `192.168.1.200/24`: same network (`192.168.1`), they talk directly.
- `192.168.1.20/24` and `192.168.2.20/24`: different networks; traffic must go through a router.

## Special address ranges

| Range | Meaning |
| --- | --- |
| `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16` | **Private** addresses (RFC 1918): used inside homes and organisations; not routed on the internet |
| `127.0.0.0/8` (usually `127.0.0.1`) | **Loopback**: the computer itself (`localhost`) |
| `169.254.0.0/16` | **Link-local**: a computer gives itself one of these when it can't get an address from DHCP; usually a sign of a problem |
| `0.0.0.0` | "This host" or "any address", depending on context |
| `255.255.255.255` | Broadcast on the local network |
| Everything else (mostly) | **Public** addresses, unique on the internet |

Your laptop at home almost certainly has a private address such as `192.168.0.105`. Many devices share one public address through **NAT** (module 4).

> [!TIP]
> If `ipconfig` shows an address starting with `169.254`, the computer didn't get an address from the network. Check the cable or Wi-Fi first, then the DHCP server (usually the router).

## What every host needs

| Setting | Example | Why |
| --- | --- | --- |
| IP address | `192.168.1.20` | Its own address |
| Subnet mask | `255.255.255.0` (`/24`) | Which addresses are local |
| Default gateway | `192.168.1.1` | Where to send traffic for other networks |
| DNS server(s) | `192.168.1.1` or a public DNS server | Where to ask for names (module 4) |

These usually arrive automatically via DHCP (module 4).

## Example: reading a configuration

```text
IPv4 Address. . . . . . . . . . . : 192.168.0.105
Subnet Mask . . . . . . . . . . . : 255.255.255.0
Default Gateway . . . . . . . . . : 192.168.0.1
```

- Network: `192.168.0.0/24`; hosts `192.168.0.1`–`192.168.0.254`; broadcast `192.168.0.255`.
- Private address (in `192.168.0.0/16`), so this computer reaches the internet through NAT on the router `192.168.0.1`.

## Try it

1. Write `10.20.30.40/16` as address and mask. What is its network address, broadcast address and number of usable hosts?
2. Are `172.16.4.10/24` and `172.16.5.10/24` on the same network?
3. Which of these are private: `10.1.2.3`, `172.32.0.1`, `192.168.50.7`, `8.8.8.8`?

Answers: mask `255.255.0.0`, network `10.20.0.0`, broadcast `10.20.255.255`, 65,534 hosts; no; `10.1.2.3` and `192.168.50.7` (`172.32.0.1` is just outside `172.16.0.0/12`, which ends at `172.31.255.255`).

## Summary

- IPv4 addresses are 32 bits, written as four octets (0–255).
- The mask (or `/prefix`) splits the address into network and host parts.
- Host bits all 0 = network address; all 1 = broadcast; usable hosts = 2^host bits − 2.
- Private ranges: `10/8`, `172.16/12`, `192.168/16`; loopback `127/8`; `169.254/16` means no DHCP answer.
- Every host needs an address, mask, gateway and DNS server.

## Key terms

- **IPv4 address:** A 32-bit address written as four octets.
- **Subnet mask:** A 32-bit value whose 1 bits mark the network part of an address.
- **CIDR notation:** Writing the mask as a prefix length, such as /24.
- **Network address:** The first address of a network, with all host bits 0.
- **Broadcast address:** The last address of a network, with all host bits 1.
- **Private address:** An address from the RFC 1918 ranges, used inside local networks.
