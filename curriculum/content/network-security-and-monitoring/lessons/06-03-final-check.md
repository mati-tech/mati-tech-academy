---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Follow one attack from prevention to detection and response
  - Show the course outcomes in a final quiz
skills: [system-network-defense, firewall-configuration, network-traffic-analysis, intrusion-detection, security-monitoring, incident-response]
sources:
  - title: "MITRE ATT&CK"
    url: https://attack.mitre.org/
  - title: "NIST SP 800-61 Rev. 3"
    url: https://csrc.nist.gov/pubs/sp/800/61/r3/final
---

## You've reached the end

You started with the threats a network faces. Now you can segment a network, write and test firewall rules, secure remote access, check TLS, DNS and Wi-Fi, scan and capture traffic, read flows and Zeek logs, run Suricata, centralise logs, triage alerts, respond to incidents and manage vulnerabilities. This lesson ties it together with one story; then the final quiz, and the capstone.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Defending a network | Name threats; apply defence in depth, least privilege and default deny; read connections; design zones, a DMZ and zero-trust steps |
| 2. Controlling traffic | Write stateful, default-deny rules; configure nftables, ufw and Windows Firewall; harden SSH; set up WireGuard |
| 3. Secure protocols | Inspect TLS and certificates; recognise DNS attacks and use DNSSEC, DoT/DoH and protective DNS; secure Wi-Fi; prevent ARP and DHCP attacks |
| 4. Seeing traffic | Scan with Nmap responsibly; capture with tcpdump and analyse with Wireshark; use flows, Zeek and baselines |
| 5. Detection | Collect and centralise logs; run Suricata and write rules; use a SIEM and triage alerts |
| 6. Response | Contain incidents and preserve evidence; prioritise and fix vulnerabilities; harden systems |

## One attack, end to end

An attacker finds the company's VPN gateway with an internet scan. It runs a version with a known, actively exploited vulnerability.

- **Prevention:** an inventory and external scan show the gateway; KEV lists the flaw; it's patched within days (6.2). The gateway requires MFA (2.3). If the attacker still gets in…
- **Segmentation:** VPN users land in a zone that can reach only specific services; the management zone is unreachable (1.3, 2.1).
- **Detection:** the attacker's scanning from the VPN zone hits default-deny rules that log drops (2.2); Suricata alerts on SMB connection attempts (5.2); Zeek and flows show a new host talking to many internal addresses (4.3); the SIEM correlates a VPN login from an unusual country after failed attempts (5.1, 5.3).
- **Response:** the analyst triages the alert, confirms it, isolates the session and account, blocks the source, preserves logs and captures with hashes and a timeline, and escalates (6.1).
- **Learning:** the lessons-learned review shortens the patch target for internet-facing appliances and adds a rule for unusual internal scanning.

Each layer reduces the chance of success or the time to notice. That's defence in depth.

## Where to go next

- **SOC analyst** skills: more SIEM practice, threat hunting, malware triage.
- **Network engineering:** routing, switching and network automation.
- **Penetration testing:** attacking, with permission, to test these defences.
- **Cloud security:** security groups, cloud logs and identity.

## Common mistakes to avoid from now on

- Testing or scanning without permission.
- "Temporary" any-any rules.
- Logs nobody reads, clocks out of sync.
- Powering off compromised machines and losing evidence.
- Prioritising by score alone.

## Try it

Draw your home or lab network. Mark zones, the firewall rules between them, what you log and where, and how you would notice a compromised device. Compare it with the review table: which layers are missing?

## Summary

- Prevention, detection and response work together; no single layer is enough.
- Default deny, least privilege, encryption, visibility and practised response are the habits that matter most.

## Key terms

- **Network security monitoring (NSM):** Collecting and analysing network data to detect and respond to intrusions.
- **Attack surface:** All the points where an attacker could try to get in.
