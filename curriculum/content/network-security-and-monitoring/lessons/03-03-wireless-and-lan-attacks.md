---
title: Wireless and LAN attacks
module: 3
position: 3
minutes: 25
objectives:
  - Choose secure Wi-Fi settings for home, office and guest networks
  - Recognise rogue access points and evil twins
  - Explain ARP spoofing and DHCP spoofing
  - Name the switch features that prevent local network attacks
skills: [system-network-defense]
sources:
  - title: "Wi-Fi Alliance: Wi-Fi security"
    url: https://www.wi-fi.org/discover-wi-fi/security
  - title: "NIST SP 800-153: Guidelines for Securing WLANs"
    url: https://csrc.nist.gov/pubs/sp/800/153/final
---

## Why this matters

Firewalls guard the edges of zones, but some attacks happen **inside** a single network segment: on the office Wi-Fi or a switch port in a meeting room. Someone in the car park, or a visitor plugging into a wall socket, should not be able to read or redirect your traffic.

## Wi-Fi security settings

| Setting | Use |
| --- | --- |
| **WPA3-Personal (SAE)** | Homes and small offices; resists offline password guessing better than WPA2 |
| **WPA2/WPA3 "transition" mode** | When some old devices can't do WPA3 |
| **WPA2/WPA3-Enterprise (802.1X)** | Companies: each user or device logs in individually (via a RADIUS server), so leavers can be removed without changing a shared password |
| **WEP, WPA (TKIP), open networks for staff** | Never |
| **WPS** | Turn off: its PIN method is easy to attack |

Also: use a long Wi-Fi passphrase if you use a shared password; put guests on a separate SSID and VLAN with internet-only access (lesson 1.3); keep access point firmware updated; and protect the admin interface.

## Rogue access points and evil twins

- A **rogue access point** is an unauthorised AP plugged into the company network, perhaps by an employee wanting better coverage. It can bypass all your Wi-Fi security.
- An **evil twin** is an attacker's AP using the same name (SSID) as a real network, to lure devices and capture logins or traffic.

Defences: wireless intrusion detection in enterprise Wi-Fi systems, 802.1X on switch ports (so unknown devices can't simply plug in), certificate checking in Enterprise Wi-Fi clients (so they won't log in to a fake network), and teaching users not to trust networks just by their name.

## ARP spoofing

On a local network, devices find each other's hardware (MAC) address with **ARP**: "who has 10.10.10.1?" ARP has no authentication, so an attacker can reply "10.10.10.1 is at **my** MAC address". Victims then send their traffic to the attacker, who forwards it on: a **man-in-the-middle**. They can read unencrypted traffic and try to downgrade or block encrypted connections.

Signs: the gateway's MAC address in `ip neigh` (Linux) or `arp -a` (Windows) suddenly changes, or two IP addresses share one MAC; Wireshark flags "duplicate use of IP address detected".

## DHCP attacks

- **Rogue DHCP server:** an attacker's DHCP server hands out a malicious gateway or DNS server.
- **DHCP starvation:** flooding requests to exhaust the address pool (a DoS, often before running a rogue server).

## Switch protections

Managed switches have features made for these attacks:

- **DHCP snooping:** only ports marked "trusted" (towards the real DHCP server) may send DHCP offers.
- **Dynamic ARP Inspection (DAI):** drops ARP replies that don't match the DHCP snooping table.
- **Port security:** limits how many MAC addresses a port may learn.
- **802.1X port authentication:** devices must authenticate before the port passes traffic.
- **Disable unused ports** and put them in an unused VLAN.

And the best defence for the data itself: **encryption** (TLS, SSH, VPN), so even a successful man-in-the-middle sees little.

## Common mistakes

- **One shared Wi-Fi password for staff and guests**, never changed.
- **Unmanaged switches** in places where visitors can plug in.
- **Ignoring certificate warnings** on Enterprise Wi-Fi.
- **Assuming the LAN is safe** and using clear-text protocols internally.

## Try it

1. Recommend Wi-Fi settings for a 40-person office with guests.
2. Users report "certificate errors" on every website, and `arp -a` on one PC shows the gateway with the same MAC address as another PC in the room. What's likely happening, and what do you do first?

Possible answers: 1. WPA3-Enterprise (or WPA2/WPA3-Enterprise) with 802.1X for staff, a separate guest SSID on its own VLAN with WPA3-Personal or a captive portal and internet-only access, WPS off, firmware updated. 2. ARP spoofing by that PC (a man-in-the-middle). Isolate that PC from the network (switch port or NAC), preserve evidence (capture, ARP tables), and follow the incident response process (lesson 6.1).

## Summary

- Use WPA3 (or WPA2/WPA3) Personal at home, Enterprise with 802.1X in companies, separate guest networks, no WEP or WPS.
- Rogue APs and evil twins are countered by detection, port authentication and certificate checking.
- ARP and DHCP have no authentication; attackers abuse them for man-in-the-middle and DoS.
- Switches defend with DHCP snooping, Dynamic ARP Inspection, port security and 802.1X; encryption protects the data anyway.

## Key terms

- **SSID:** A Wi-Fi network's name.
- **802.1X:** Port-based network access control with individual authentication.
- **Evil twin:** A fake access point imitating a real one.
- **ARP spoofing:** Sending forged ARP replies to redirect traffic.
- **DHCP snooping:** A switch feature that blocks DHCP offers from untrusted ports.
