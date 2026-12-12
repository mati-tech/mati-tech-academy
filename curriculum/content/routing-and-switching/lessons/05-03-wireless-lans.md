---
title: Wireless LANs
module: 5
position: 3
minutes: 25
objectives:
  - Explain 802.11 standards, channels and roaming
  - Describe controller-based and cloud-managed WLANs
  - Secure Wi-Fi with WPA3 and 802.1X
skills: [lan-switching, network-device-operations]
sources:
  - title: "Wi-Fi Alliance: Wi-Fi 7 and security"
    url: https://www.wi-fi.org/discover-wi-fi/security
  - title: "Cisco: Enterprise mobility design guide"
    url: https://www.cisco.com/c/en/us/td/docs/wireless/controller/8-5/Enterprise-Mobility-8-5-Design-Guide/Enterprise_Mobility_8-5_Deployment_Guide.html
  - title: "IEEE 802.11 working group"
    url: https://www.ieee802.org/11/
---

## Why this matters

For most users, "the network" is Wi-Fi. Enterprise wireless must cover buildings without dead spots, let people walk between access points during calls, separate guests from staff and resist attacks. Network engineers design, configure and troubleshoot it alongside the wired network it connects to.

## Standards and bands

| Generation | Standard | Bands | Notes |
| --- | --- | --- | --- |
| Wi-Fi 5 | 802.11ac | 5 GHz | Still common |
| Wi-Fi 6 / 6E | 802.11ax | 2.4/5 (6E adds 6 GHz) | OFDMA, better in crowded spaces |
| Wi-Fi 7 | 802.11be | 2.4/5/6 GHz | 320 MHz channels, multi-link operation |

- **2.4 GHz:** longer range, only **3 non-overlapping channels (1, 6, 11)**, crowded.
- **5 GHz:** many channels, some need **DFS** (radar avoidance).
- **6 GHz:** lots of clean spectrum; requires WPA3.
- Wider channels (40/80/160 MHz) give speed but fewer channels: in dense offices use 20–40 MHz on 5 GHz.

## Design basics

- **Site survey:** predictive (Ekahau, Hamina) then on-site validation; plan for **capacity** (users per AP) as well as coverage.
- Aim for about −67 dBm signal and good signal-to-noise for voice; ~15–20% cell overlap for roaming.
- Avoid co-channel interference by alternating channels; lower power rather than "max power everywhere".
- APs are powered by **PoE** (802.3at/bt) from access switches; uplinks of 2.5/5 Gbit/s for Wi-Fi 6E/7.

## Architectures

| Architecture | Notes |
| --- | --- |
| **Autonomous APs** | Each configured separately; homes and very small sites |
| **Controller-based** | APs managed by a WLAN controller (WLC) using CAPWAP tunnels; central config, RF management, roaming |
| **Cloud-managed** | Meraki, Mist, Aruba Central, UniFi: managed from a cloud dashboard; local switching |

Each **SSID** maps to a VLAN: for example Corp → VLAN 10, Guest → VLAN 20 (isolated, internet only), IoT → VLAN 40. Keep SSIDs few (each one adds beacon overhead).

**Roaming:** clients decide when to roam; 802.11r (fast transition), 802.11k (neighbour reports) and 802.11v help them roam quickly, important for voice calls.

## Security

- **WPA3-Enterprise** (or WPA2-Enterprise) with **802.1X/EAP-TLS** for staff: per-user credentials, certificates, RADIUS-assigned VLANs.
- **WPA3-Personal (SAE)** for small sites; never WEP or WPA/TKIP.
- **Guest:** captive portal or a separate PSK, client isolation, bandwidth limits, internet-only ACL.
- **Wireless IPS** detects rogue APs and evil-twin SSIDs.
- **PMF** (protected management frames) prevents deauthentication attacks (mandatory in WPA3).

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Slow in one area | Signal and SNR, interference, too many clients, channel width |
| Drops when moving | Roaming settings, coverage gaps, sticky clients |
| Connected, no IP | SSID-VLAN mapping, trunk to AP, DHCP scope |
| Authentication fails | RADIUS reachability, certificates, time/date |

## Common mistakes

- **Maximum transmit power everywhere**, creating interference and sticky clients.
- **Too many SSIDs.**
- **Guest Wi-Fi on the corporate VLAN.**
- **Shared PSKs for staff** that never change.

## Try it

A busy lecture hall with 200 students has poor Wi-Fi despite strong signal. Why, and what would you change?

Possible answer: It's a capacity problem: too many clients per AP and channel contention. Add more APs (directional or under-seat) at lower power on different 5/6 GHz channels with 20–40 MHz widths, disable low data rates, enable band steering to 5/6 GHz, and ensure uplinks and DHCP scopes are big enough.

## Summary

- Know Wi-Fi 5/6/6E/7, bands and channel planning; design for capacity as well as coverage.
- Controller-based and cloud-managed WLANs map SSIDs to VLANs and manage RF and roaming.
- Secure with WPA3/802.1X, isolate guests, detect rogues; troubleshoot RF, roaming, VLAN and authentication issues.

## Key terms

- **SSID:** A wireless network name.
- **WLC:** Wireless LAN controller.
- **CAPWAP:** Protocol between APs and controllers.
- **WPA3 / SAE:** Current Wi-Fi security and its password handshake.
- **Site survey:** Planning and validating RF coverage.
