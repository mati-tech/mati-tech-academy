---
title: Network threats and defence in depth
module: 1
position: 1
minutes: 20
preview: true
objectives:
  - Name the most common threats to an organisation's network
  - Explain the CIA triad in network terms
  - Describe defence in depth and why no single control is enough
  - Describe the course lab you'll use
skills: [system-network-defense]
sources:
  - title: "CISA: Cross-Sector Cybersecurity Performance Goals"
    url: https://www.cisa.gov/cross-sector-cybersecurity-performance-goals
  - title: "MITRE ATT&CK"
    url: https://attack.mitre.org/
---

## Why this matters

Almost every attack crosses a network at some point: a phishing link downloads malware, the malware calls home to its operator, the attacker moves from one computer to the next and finally copies data out. A defender who understands the network can **block** many of these steps and **see** the rest. That's what this course teaches: controlling traffic and watching it.

## What we protect: the CIA triad

- **Confidentiality:** only authorised people read data. Threat: someone sniffing unencrypted traffic.
- **Integrity:** data isn't changed without permission. Threat: an attacker altering DNS answers to send users to a fake site.
- **Availability:** services keep working. Threat: a denial-of-service (DoS) attack flooding a server.

## Common network threats

| Threat | What happens |
| --- | --- |
| **Reconnaissance** | Scanning to find live hosts, open ports and old software |
| **Exploitation of exposed services** | Attacking an unpatched VPN, web server or remote desktop reachable from the internet |
| **Credential attacks** | Guessing or reusing passwords against SSH, RDP, VPN or email (brute force, password spraying) |
| **Malware and command and control (C2)** | Infected machines contacting the attacker's servers for instructions |
| **Lateral movement** | Moving from the first infected machine to servers and admin accounts inside the network |
| **Eavesdropping and man-in-the-middle** | Reading or changing traffic on a shared network (rogue Wi-Fi, ARP spoofing) |
| **Data exfiltration** | Copying data out, sometimes hidden in DNS or HTTPS |
| **Denial of service** | Overloading a service or link so legitimate users can't use it |

Real attacks chain these together. Frameworks such as **MITRE ATT&CK** list the techniques attackers use at each stage, which helps defenders ask "would we block or notice this?"

## Defence in depth

No control is perfect: firewalls get misconfigured, users click links, patches arrive late. **Defence in depth** means layering several independent controls so that one failure doesn't mean a breach:

1. **Perimeter:** a firewall allowing only needed services from the internet.
2. **Segmentation:** separate zones so a compromised laptop can't reach the database directly.
3. **Secure access:** VPN or hardened SSH with keys and multi-factor authentication.
4. **Encryption:** TLS for traffic, so eavesdropping gains little.
5. **Host hardening:** patched systems, host firewalls, minimal services.
6. **Monitoring and detection:** logs, intrusion detection and alerting, so you notice what got through.
7. **Response:** a plan and people ready to act.

Two principles run through all of them: **least privilege** (allow only what's needed) and **default deny** (block everything not explicitly allowed).

## Prevention and detection

Prevention (firewalls, patching) reduces how often attacks succeed. Detection (monitoring) shortens how long an attacker stays unnoticed. Organisations need both: the first modules of this course focus on prevention, the later ones on seeing and responding.

## Your lab, and the rules

You'll practise on machines you control:

- a Linux virtual machine (Ubuntu or Debian), and ideally a second VM or device to test from;
- Wireshark and Nmap on your own computer;
- optionally, public test targets that explicitly allow it, such as `scanme.nmap.org`.

**Only scan, capture or test networks and systems you own or have written permission to test.** Scanning or intercepting other people's networks can be illegal, even "just to look", and on a work network it can break rules or trigger incident response. This applies to every exercise in the course.

## Common mistakes

- **Relying on the perimeter firewall alone** ("we have a firewall, we're safe").
- **Flat networks** where every device can reach every other device.
- **Collecting logs nobody reads.**
- **Testing tools on networks you don't own.**

## Try it

For each control, name the layer and the threat it mainly addresses:

1. Blocking RDP (port 3389) from the internet.
2. Putting the database servers in their own network zone.
3. Alerting when a workstation suddenly sends gigabytes to an unknown server at night.

Possible answers: 1. Perimeter; exploitation of exposed services and credential attacks. 2. Segmentation; lateral movement. 3. Monitoring and detection; data exfiltration.

## Summary

- Network threats include reconnaissance, exploitation, credential attacks, C2, lateral movement, eavesdropping, exfiltration and DoS.
- Defence in depth layers perimeter, segmentation, secure access, encryption, hardening, monitoring and response.
- Least privilege and default deny guide every rule.
- Only test systems you own or are authorised to test.

## Key terms

- **CIA triad:** Confidentiality, integrity and availability.
- **Defence in depth:** Several independent layers of security controls.
- **Lateral movement:** An attacker moving from one compromised system to others.
- **Command and control (C2):** Communication between malware and the attacker.
- **Default deny:** Blocking everything not explicitly allowed.
