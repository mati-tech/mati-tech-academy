---
title: MAC addresses and ARP
module: 3
position: 1
minutes: 25
objectives:
  - Read a MAC address and explain what it identifies
  - Explain how ARP finds the MAC address that belongs to an IP address
  - Explain why a host sends traffic for other networks to its default gateway
skills: [ip-addressing-subnetting]
sources:
  - title: "RFC 826: An Ethernet Address Resolution Protocol"
    url: https://www.rfc-editor.org/rfc/rfc826
  - title: "Wikipedia: MAC address"
    url: https://en.wikipedia.org/wiki/MAC_address
---

## Why this matters

On a local network, frames are delivered by **MAC address**, but programs only know **IP addresses**. **ARP** connects the two. When a computer "can't reach the router" even though the cable is fine, an ARP or gateway problem is often the reason, and ARP's simplicity is also why some attacks on local networks are possible.

## MAC addresses

Every network interface (an Ethernet port, a Wi-Fi card) has a **MAC address** (media access control address): a 48-bit number written as six pairs of hexadecimal digits:

```text
3c:22:fb:1a:9e:47
3C-22-FB-1A-9E-47
```

Both notations mean the same; Windows uses dashes, Linux and macOS use colons.

- The first half usually identifies the **manufacturer** (the OUI, organisationally unique identifier).
- The address `ff:ff:ff:ff:ff:ff` is the **broadcast** address: a frame sent to it goes to every device on the LAN.
- MAC addresses only matter **within one local network**; routers don't forward them (lesson 2 of module 2).

> [!NOTE]
> Phones and laptops now often use a **random ("private") MAC address** for each Wi-Fi network, to make it harder to track people as they move between networks. So the MAC address you see isn't always the one burnt into the hardware.

### Find yours

| System | Command | Look for |
| --- | --- | --- |
| Windows | `ipconfig /all` | "Physical Address" |
| macOS | `ifconfig en0` | `ether` |
| Linux | `ip link` | `link/ether` |

## ARP: from IP address to MAC address

Your laptop (`192.168.1.20`) wants to send a packet to the printer (`192.168.1.50`) on the same LAN. It knows the printer's IP address, but to build an Ethernet frame it needs the printer's **MAC address**. **ARP** (Address Resolution Protocol) finds it:

1. **ARP request (broadcast):** "Who has 192.168.1.50? Tell 192.168.1.20." Sent to `ff:ff:ff:ff:ff:ff`, so every device on the LAN receives it.
2. **ARP reply (unicast):** only the printer answers: "192.168.1.50 is at 3c:22:fb:1a:9e:47."
3. The laptop stores the answer in its **ARP cache** for a while and sends the frame.

See the cache with `arp -a` (Windows, macOS, Linux) or `ip neigh` (Linux).

## The default gateway

What if the destination is **not** on the local network, for example a web server on the internet? ARP only works within the LAN (broadcasts don't cross routers), so the laptop can't ask for the web server's MAC address.

Instead, every host is configured with a **default gateway**: the IP address of its router on the LAN. The rule is:

- **Destination on my network?** ARP for the destination's MAC address and send it directly.
- **Destination on another network?** ARP for the **gateway's** MAC address and send the frame to the router. The router takes it from there.

How does a host know whether an address is "on my network"? It compares it with its own address using the **subnet mask**, which the next two lessons explain.

## Example: two destinations

Laptop `192.168.1.20`, mask `255.255.255.0`, gateway `192.168.1.1`.

| Destination | On my network? | Frame sent to the MAC address of… |
| --- | --- | --- |
| `192.168.1.50` (printer) | Yes | The printer |
| `203.0.113.10` (web server) | No | The gateway, `192.168.1.1` |

If the gateway is set wrong (for example `192.168.1.254`, where there's no router), the laptop can still print but can't reach the internet: a classic fault.

> [!WARNING]
> ARP has no authentication: a device can claim to be the gateway. This is called **ARP spoofing**, and it lets an attacker on the same LAN intercept traffic. It's one reason to treat public Wi-Fi as untrusted and to use HTTPS and VPNs. (Practising attacks is only legal on your own lab network.)

## Try it

Run `ipconfig /all` (Windows) or `ip addr` and `ip route` (Linux), or `ifconfig` and `netstat -rn` (macOS). Write down your MAC address, IP address and default gateway. Then run `arp -a`: is your gateway's IP address in the ARP cache, and with which MAC address?

## Summary

- A MAC address is a 48-bit hardware address used to deliver frames within one LAN.
- `ff:ff:ff:ff:ff:ff` is the broadcast address.
- ARP broadcasts "who has this IP?" and the owner replies with its MAC address; answers are cached.
- Traffic for other networks goes to the default gateway (the router's MAC address).
- ARP has no security, so local attackers can spoof it.

## Key terms

- **MAC address:** The hardware address of a network interface, used within a LAN.
- **Broadcast:** A frame sent to every device on the local network.
- **ARP:** The protocol that finds the MAC address for an IP address on the local network.
- **ARP cache:** A host's table of recently learned IP-to-MAC mappings.
- **Default gateway:** The router a host sends traffic to when the destination is on another network.
