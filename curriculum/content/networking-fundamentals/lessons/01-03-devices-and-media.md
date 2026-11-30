---
title: Devices and media
module: 1
position: 3
minutes: 25
objectives:
  - Explain what switches, routers, access points and modems do
  - Compare copper, fibre and wireless media
  - Identify the devices and cables in a typical home or office network
skills: [network-models]
sources:
  - title: "Wikipedia: Network switch"
    url: https://en.wikipedia.org/wiki/Network_switch
  - title: "Wikipedia: Router (computing)"
    url: https://en.wikipedia.org/wiki/Router_(computing)
  - title: "Wikipedia: Ethernet over twisted pair"
    url: https://en.wikipedia.org/wiki/Ethernet_over_twisted_pair
---

## Why this matters

Network problems are often physical: a loose cable, a weak Wi-Fi signal, a switch without power. Knowing what each box does tells you where to look, what to buy and how to explain a fault to a provider. It's also the vocabulary of every network diagram.

## Network devices

| Device | Works with | What it does |
| --- | --- | --- |
| **Switch** | Devices on the **same** local network | Connects devices in a LAN and forwards each frame only to the port where the destination device is |
| **Router** | **Different** networks | Connects networks together (for example your LAN and the internet) and chooses where to send each packet |
| **Wireless access point (AP)** | Wi-Fi devices | Connects wireless devices to a wired network |
| **Modem** | The provider's line | Converts the signal on the phone line, cable or fibre (an ONT for fibre) into data your router understands |
| **Firewall** | Traffic between networks | Allows or blocks traffic according to rules |

A simple way to remember it: **switches connect devices; routers connect networks.**

### The "home router"

The box your provider gives you is usually **several devices in one**: a modem, a router, a small switch (the 4 or so LAN ports at the back), a Wi-Fi access point, a firewall, and services such as DHCP (module 4). Offices use separate devices because they need more ports, more speed and more control.

### Hubs (historical)

Older networks used **hubs**, which copied every incoming signal out of every port, so all devices shared the bandwidth and saw each other's traffic. Switches replaced them because they send each frame only where it needs to go.

## Media

### Copper: twisted-pair cable

The usual office and home network cable has eight wires twisted in pairs (the twisting reduces interference) and an **RJ45** plug. Cables are sold in **categories**: higher categories support higher speeds. Category 5e and Category 6 are common for 1 Gbit/s Ethernet. Twisted-pair Ethernet links are limited to **100 metres** per cable run.

### Fibre optic cable

Fibre carries light through thin glass strands:

- much higher speeds and much longer distances than copper;
- immune to electrical interference;
- used between buildings, in data centres, for provider backbones, and increasingly all the way into homes ("fibre to the home").

### Wireless

- **Wi-Fi** (IEEE 802.11) connects devices to an access point by radio. It's convenient, but the speed depends on distance, walls, interference and how many devices share the access point.
- **Mobile networks** (4G, 5G) connect to the provider's network over long distances.
- **Bluetooth** connects personal devices over short distances.

| Medium | Speed | Distance | Main use |
| --- | --- | --- | --- |
| Twisted-pair copper | Up to multi-gigabit | Up to 100 m per run | Desks, servers, access points |
| Fibre | Very high | From metres to many kilometres | Backbones, between buildings, data centres, provider lines |
| Wi-Fi | Varies a lot | Tens of metres indoors | Laptops, phones, IoT |

> [!TIP]
> For anything that stays in one place and needs reliable speed (a desktop, a games console, a TV, an access point), use a cable. Use Wi-Fi for things that move.

## Example: following a web request out of your home

1. Your laptop sends data over **Wi-Fi** to the home router's **access point**.
2. The **router** sees that the destination is on the internet, not on your LAN, and sends the data towards your provider.
3. The **modem** (or fibre ONT) puts the data onto the provider's line.
4. The provider's **routers** pass it network by network across **fibre** backbones to the destination.

## Try it

Look at your home router (or a photo of one online, if you can't). Find the WAN or internet port, the LAN ports and the indicator lights. Which functions from the table above does this one box perform?

## Summary

- Switches connect devices within a LAN; routers connect different networks.
- Access points connect Wi-Fi devices; modems connect to the provider's line; firewalls filter traffic.
- A home router combines a modem, router, switch, access point and firewall.
- Twisted-pair copper (RJ45, up to 100 m), fibre (fast, long distance) and wireless (convenient, variable) are the main media.

## Key terms

- **Switch:** A device that connects devices in a LAN and forwards frames to the right port.
- **Router:** A device that connects networks and forwards packets between them.
- **Access point:** A device that connects wireless clients to a wired network.
- **Modem:** A device that converts the provider's line signal into data.
- **Twisted-pair cable:** Copper network cable with wires twisted in pairs, using RJ45 plugs.
- **Fibre optic cable:** Cable that carries data as light through glass strands.
