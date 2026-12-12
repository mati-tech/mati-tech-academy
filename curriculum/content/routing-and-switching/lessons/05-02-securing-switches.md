---
title: Securing switches
module: 5
position: 2
minutes: 25
objectives:
  - Configure port security, DHCP snooping and Dynamic ARP Inspection
  - Explain 802.1X network access control
  - Harden device management planes
skills: [lan-switching, network-device-operations]
sources:
  - title: "Cisco: Catalyst security configuration guide"
    url: https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-9/configuration_guide/sec/b_179_sec_9300_cg.html
  - title: "NSA: Network Infrastructure Security Guide"
    url: https://media.defense.gov/2022/Jun/15/2003018261/-1/-1/0/CTR_NSA_NETWORK_INFRASTRUCTURE_SECURITY_GUIDE_20220615.PDF
  - title: "IEEE 802.1X: Port-Based Network Access Control"
    url: https://standards.ieee.org/ieee/802.1X/7345/
---

## Why this matters

Anyone who can plug into a wall port is inside your network. Attackers on the LAN can run a rogue DHCP server, poison ARP caches to intercept traffic, or flood MAC tables. Switches have built-in features to stop these attacks, and the devices themselves must be hardened because owning a switch means owning everything through it.

## Layer 2 attacks and defences

| Attack | What happens | Defence |
| --- | --- | --- |
| MAC flooding | Fills the MAC table so the switch floods all traffic | **Port security** (limit MACs per port) |
| Rogue DHCP server | Hands out a malicious gateway/DNS | **DHCP snooping** |
| ARP spoofing / poisoning | Attacker claims the gateway's IP, intercepting traffic | **Dynamic ARP Inspection (DAI)** |
| IP/MAC spoofing | Using someone else's address | **IP Source Guard** |
| VLAN hopping | Switch spoofing (DTP), double tagging | Disable DTP, unused native VLAN (lesson 2.1) |
| Rogue switches/loops | Loops, STP root takeover | BPDU Guard, Root Guard |
| Rogue RAs (IPv6) | Malicious IPv6 gateway | RA Guard |

## Configuration

```text
interface range gi1/0/1 - 46
 switchport mode access
 switchport port-security
 switchport port-security maximum 2          ! PC + phone
 switchport port-security violation restrict  ! drop and log (shutdown is stricter)
 switchport port-security mac-address sticky
 ip dhcp snooping limit rate 15

ip dhcp snooping
ip dhcp snooping vlan 10,20,30
no ip dhcp snooping information option        ! often needed with some DHCP servers
interface gi1/0/48
 ip dhcp snooping trust                       ! uplink towards the real DHCP server
 ip arp inspection trust

ip arp inspection vlan 10,20,30              ! validates ARP against the snooping binding table
```

DHCP snooping builds a **binding table** (MAC, IP, VLAN, port) that DAI and IP Source Guard use. Ports with static IPs need static bindings or ARP ACLs.

`show port-security`, `show ip dhcp snooping binding`, `show ip arp inspection statistics`, `show interfaces status err-disabled` (and `errdisable recovery` for automatic recovery).

## 802.1X

**802.1X** authenticates devices *before* the port opens:

- **Supplicant** (the PC's 802.1X client) → **authenticator** (the switch) → **authentication server** (RADIUS: Cisco ISE, Aruba ClearPass, Microsoft NPS, FreeRADIUS).
- EAP-TLS (certificates) is strongest; PEAP uses passwords.
- RADIUS can assign a **VLAN or ACL** per user/device; unknown devices go to a guest or quarantine VLAN.
- Printers and cameras without 802.1X use **MAB** (MAC authentication bypass), weaker, so place them in restricted VLANs.

## Hardening the device itself

- SSH only, AAA (TACACS+/RADIUS), strong secrets, management ACLs, a dedicated management VLAN/VRF.
- Disable unused services (HTTP server, CDP/LLDP on edge ports facing untrusted users, Smart Install on older Cisco).
- **NTP**, **syslog** and **SNMPv3** (authPriv), not SNMP v1/v2c with "public".
- Keep software updated (network devices are frequent targets), back up configs, compare against a baseline (CIS benchmarks).
- **Control plane policing** to protect the CPU from floods.
- Shut down unused ports and put them in a parking VLAN; physical security for wiring closets.

## Common mistakes

- **Enabling DHCP snooping without trusting the uplink**, breaking DHCP for everyone.
- **Enabling DAI before snooping bindings exist**, blocking static-IP devices.
- **Port security maximum 1** on ports with an IP phone and PC.
- **SNMP community "public"** with write access.

## Try it

After enabling DHCP snooping on an access switch, no PCs get addresses. What's the likely cause?

Possible answer: The uplink towards the DHCP server (or relay) isn't configured as trusted, so DHCP offers arriving there are dropped; or option 82 insertion is rejected by the server/relay. Configure `ip dhcp snooping trust` on the uplink (and trunk/port-channel) and adjust the option 82 setting.

## Summary

- Port security, DHCP snooping, DAI, IP Source Guard, BPDU/Root/RA Guard stop common layer 2 attacks.
- 802.1X authenticates devices before access, with RADIUS assigning VLANs or ACLs; MAB for devices without supplicants.
- Harden management: SSH, AAA, SNMPv3, logging, updates, unused ports shut.

## Key terms

- **Port security:** Limiting MAC addresses on a port.
- **DHCP snooping:** Blocking DHCP server messages on untrusted ports.
- **Dynamic ARP Inspection:** Validating ARP packets against known bindings.
- **802.1X:** Port-based network access control.
- **MAB:** MAC authentication bypass.
