---
title: Short-range wireless
module: 2
position: 1
minutes: 30
objectives:
  - Compare BLE, Wi-Fi, Zigbee and Thread
  - Explain Matter for smart homes
  - Choose topologies
skills: [iot-architecture-connectivity]
sources:
  - title: "Bluetooth SIG: Bluetooth Low Energy"
    url: https://www.bluetooth.com/learn-about-bluetooth/tech-overview/
  - title: "Thread Group: What is Thread"
    url: https://www.threadgroup.org/What-is-Thread
  - title: "Connectivity Standards Alliance: Matter"
    url: https://csa-iot.org/all-solutions/matter/
---

## Why this matters

Inside buildings, factories and homes, most IoT devices connect over short-range radio. The choice decides battery life, how many devices you can connect, how far they reach through walls, whether a phone can talk to them directly and which ecosystems they work with. There's no best radio, only the right one for a use case.

## The main options

| Technology | Range (indoor) | Data rate | Power | Topology | Typical use |
|---|---|---|---|---|---|
| **Wi-Fi** (2.4/5/6 GHz; Wi-Fi 6 TWT, Wi-Fi HaLow 802.11ah) | 20–50 m | High (Mbit/s+) | High (HaLow and TWT reduce it) | Star (access points) | Cameras, mains-powered devices, gateways |
| **Bluetooth Low Energy (BLE)** | 10–50 m (more with Coded PHY) | Up to 2 Mbit/s | Very low | Point-to-point, broadcast (beacons), mesh | Wearables, phone-connected devices, beacons, sensors |
| **Zigbee** (802.15.4) | 10–30 m per hop | 250 kbit/s | Low | Mesh | Lighting, building automation (legacy smart home) |
| **Thread** (802.15.4, IPv6) | 10–30 m per hop | 250 kbit/s | Low | Self-healing IPv6 mesh with border routers | Smart home (Matter), building sensors |
| **Z-Wave** (sub-GHz) | 30–100 m | 100 kbit/s | Low | Mesh | Smart home security, mostly certain markets |
| **UWB** | 10–50 m | High | Medium | Point-to-point | Precise indoor positioning (cm-level), digital keys |
| **NFC / RFID** | cm (NFC), metres (UHF RFID) | Low | Passive tags need no battery | Reader–tag | Payments, access cards, inventory tracking |

All of these use **license-free bands** (2.4 GHz and sub-GHz such as 868 MHz in Europe and Russia, 915 MHz in the Americas) with power and duty-cycle rules set by regulators.

## Topologies

- **Star**: devices talk to a central hub or access point; simple, the hub is a single point of failure, range limited by one hop.
- **Mesh**: devices relay each other's messages (Zigbee, Thread, BLE Mesh); extends coverage and heals around failures; mains-powered devices usually act as routers while battery devices sleep as end devices.
- **Broadcast**: BLE advertising sends data to any listener without connecting (beacons, simple sensors to a gateway), very energy-efficient.

## Matter

**Matter** (from the Connectivity Standards Alliance, launched 2022) is an application-layer standard for smart home devices that runs over **Wi-Fi, Thread and Ethernet**, uses BLE for commissioning, works locally without the cloud, and is supported by Apple, Google, Amazon and Samsung ecosystems. Thread **border routers** (often built into smart speakers and hubs) connect Thread meshes to IP networks. For new consumer devices, Matter over Thread (battery sensors) or Matter over Wi-Fi (mains devices) is the default choice in many markets.

## Choosing

- **Battery sensor, data to a phone app**: BLE.
- **Many battery sensors in a building**: Thread or Zigbee mesh to a border router or gateway, or BLE advertising to gateways.
- **Mains-powered, high data (cameras)**: Wi-Fi or Ethernet.
- **Consumer smart home**: Matter (Thread or Wi-Fi).
- **Long range outdoors or across a campus**: LPWAN (lesson 2.2).

Always test in the **real environment**: concrete walls, metal shelving, water (including people) and interference from Wi-Fi networks change range dramatically.

## Common mistakes

- **Wi-Fi for battery sensors** that need years of life.
- **Assuming lab range** in a basement or warehouse.
- **Mesh networks with too few routers** (only battery devices can't relay).
- **Ignoring 2.4 GHz congestion** in offices.
- **Proprietary radios** that lock customers into one vendor's hub.

## Try it

A hotel wants room temperature and window-open sensors in 400 rooms, battery-powered, with data in its building management system. Recommend a technology.

Possible answer: a Thread (or Zigbee) mesh with mains-powered routers (for example in thermostats or corridor devices) and battery end-device sensors, connected through border routers/gateways to the building management system over IP; or BLE advertising sensors with BLE-to-Ethernet gateways per floor. Survey radio coverage on a sample floor first; Wi-Fi would drain batteries.

## Summary

- Wi-Fi, BLE, Zigbee, Thread, Z-Wave, UWB and NFC/RFID trade range, data rate, power and topology.
- Star, mesh and broadcast topologies suit different scales and power budgets.
- Matter unifies smart home devices over Thread and Wi-Fi; choose by power, data, ecosystem and real-site testing.

## Key terms

- **BLE:** Bluetooth Low Energy.
- **802.15.4:** The low-power radio standard under Zigbee and Thread.
- **Mesh network:** Devices relay messages for each other.
- **Border router:** Connects a Thread mesh to IP networks.
- **Matter:** A smart home interoperability standard.
