---
title: Responding to network incidents
module: 6
position: 1
minutes: 25
objectives:
  - Describe the incident response life cycle
  - Contain a network incident without destroying evidence
  - Collect and preserve network evidence
  - Write an incident report and lessons learned
skills: [incident-response, security-monitoring]
sources:
  - title: "NIST SP 800-61 Rev. 3: Incident Response Recommendations and Considerations for Cybersecurity Risk Management"
    url: https://csrc.nist.gov/pubs/sp/800/61/r3/final
  - title: "CISA: Incident response playbooks"
    url: https://www.cisa.gov/resources-tools/resources/federal-government-cybersecurity-incident-and-vulnerability-response-playbooks
---

## Why this matters

Detection is only useful if someone acts. In an incident, people are stressed and time matters: the difference between one infected laptop and an encrypted company is often hours. A prepared, practised process prevents both panic ("unplug everything!") and paralysis.

## The life cycle

NIST's incident response guidance (SP 800-61) has long described four phases, and Revision 3 (2025) places them inside the NIST Cybersecurity Framework 2.0 functions (govern, identify, protect, detect, respond, recover). The practical cycle is the same:

1. **Preparation:** contacts, roles, playbooks, tools, logging, backups, and practice exercises.
2. **Detection and analysis:** confirm the incident, find its scope (which hosts, accounts, data), assess severity.
3. **Containment, eradication and recovery:** stop the spread, remove the attacker's access and tools, restore normal service safely.
4. **Post-incident activity:** lessons learned and improvements.

## Containment options in the network

Choose the smallest action that stops the damage, and record exactly what you did and when:

| Action | Effect | Trade-off |
| --- | --- | --- |
| Isolate a host (EDR network isolation, switch port into a quarantine VLAN, NAC) | Stops spread and C2, keeps the machine running | Need the right tools ready |
| Block an IP or domain at the firewall, DNS or proxy | Cuts C2 or exfiltration for everyone | The attacker may switch addresses |
| Disable an account, revoke sessions and tokens, reset credentials | Stops a stolen identity | May disrupt the user's work |
| Disconnect a segment or the internet connection | Stops everything quickly | Major business impact; for severe cases such as spreading ransomware |

Prefer **isolating** a running machine over switching it off: powering off destroys memory evidence (running processes, network connections, encryption keys). Don't alert the attacker unnecessarily (for example by emailing a compromised mailbox about the incident), and coordinate actions so the attacker can't simply move elsewhere.

## Evidence

Collect before it disappears, and keep it safe:

- **Logs:** firewall, VPN, DNS, proxy, IDS, authentication, from the central store; extend retention for the period involved.
- **Network data:** flows and Zeek logs, and targeted packet captures of ongoing suspicious traffic.
- **Host data:** memory and disk images, taken by trained people with proper tools.
- **Notes:** a timeline in UTC of everything observed and every action taken, by whom.

Calculate hashes (for example `sha256sum capture.pcap`) of evidence files, store them read-only, and record who handled them (**chain of custody**), especially if legal action is possible.

## Communication

Know in advance who decides and who must be told: management, IT owners, legal and data protection (personal data breaches may have legal notification deadlines, for example 72 hours to the supervisory authority under the GDPR in the EU; requirements depend on your country), and sometimes customers, partners and the police. Use a communication channel the attacker can't read if email or chat may be compromised.

## Eradication, recovery and lessons learned

- Remove malware and attacker accounts, close the entry point (patch, fix the firewall rule, enforce MFA), and **reset credentials** the attacker may have.
- Restore from clean backups, rebuild compromised systems rather than "cleaning" them where possible, and **monitor closely** afterwards: attackers often try to return.
- Within days, hold a **blameless lessons-learned meeting**: timeline, what worked, what didn't, root cause, and concrete actions with owners and dates.

## Common mistakes

- **Pulling the power** on everything and losing evidence.
- **Acting before understanding the scope**, so the attacker keeps access elsewhere.
- **No timeline**, so the report is guesswork.
- **Skipping lessons learned**, so the same thing happens again.

## Try it

IDS alerts show a workstation (10.10.10.34) beaconing to 203.0.113.50 every 60 seconds; flows show 2 GB sent there overnight. List your first five actions in order.

Possible answer: 1. Confirm the evidence (flows, DNS lookups, IDS details) and open an incident record with a UTC timeline. 2. Isolate the workstation from the network (EDR or quarantine VLAN), keeping it powered on. 3. Block 203.0.113.50 and its domain at the firewall and DNS, and search all logs for other hosts contacting it. 4. Preserve evidence: export relevant logs and flows, capture memory with the forensic team, hash and store files. 5. Inform the incident lead and data protection or legal, because data may have left; disable or reset the user's credentials.

## Summary

- Prepare; detect and analyse; contain, eradicate and recover; learn.
- Contain with the smallest effective action; isolate rather than power off.
- Preserve logs, flows, captures and host evidence with hashes, a UTC timeline and chain of custody.
- Communicate through safe channels, meet legal deadlines, rebuild cleanly and hold lessons-learned reviews.

## Key terms

- **Incident:** An event that actually or potentially harms the confidentiality, integrity or availability of systems or data.
- **Containment:** Limiting the spread and impact of an incident.
- **Eradication:** Removing the attacker's access and tools.
- **Chain of custody:** A record of who handled evidence and when.
- **Lessons learned:** A review after an incident to improve defences and processes.
