---
title: Threat intelligence and MITRE ATT&CK
module: 2
position: 1
minutes: 30
objectives:
  - Use ATT&CK tactics and techniques to describe attacks
  - Use indicators of compromise and their limits
  - Apply the pyramid of pain
skills: [security-monitoring-detection]
sources:
  - title: "MITRE ATT&CK Enterprise matrix"
    url: https://attack.mitre.org/matrices/enterprise/
  - title: "David Bianco: The Pyramid of Pain"
    url: https://detect-respond.blogspot.com/2013/03/the-pyramid-of-pain.html
  - title: "CISA: Known Exploited Vulnerabilities catalog"
    url: https://www.cisa.gov/known-exploited-vulnerabilities-catalog
---

## Why this matters

Defenders need a shared language for what attackers do, and a way to prioritise which behaviours to detect. **MITRE ATT&CK** is that language, used in detections, reports, tools and job interviews. **Threat intelligence** tells you which attackers and techniques matter to your organisation.

## MITRE ATT&CK

ATT&CK is a public knowledge base of real attacker behaviour, organised as:

- **Tactics**: the attacker's goal at a stage (14 in the enterprise matrix): Reconnaissance, Resource Development, Initial Access, Execution, Persistence, Privilege Escalation, Defense Evasion, Credential Access, Discovery, Lateral Movement, Collection, Command and Control, Exfiltration, Impact.
- **Techniques and sub-techniques**: how they achieve it, with IDs. For example **T1566.001** Phishing: Spearphishing Attachment, **T1059.001** Command and Scripting Interpreter: PowerShell, **T1003.001** OS Credential Dumping: LSASS Memory, **T1486** Data Encrypted for Impact.
- **Groups and software**: which threat actors and malware use which techniques.
- **Mitigations and data sources**: what helps prevent and detect each technique.

A ransomware intrusion described with ATT&CK:

| Step | Tactic | Technique |
|---|---|---|
| Malicious invoice email with a macro | Initial Access | T1566.001 |
| Macro launches PowerShell | Execution | T1059.001 |
| Scheduled task for persistence | Persistence | T1053.005 |
| Mimikatz reads LSASS | Credential Access | T1003.001 |
| RDP to file servers with stolen admin | Lateral Movement | T1021.001 |
| Data uploaded to cloud storage | Exfiltration | T1567.002 |
| Files encrypted | Impact | T1486 |

Each step is a chance to detect and stop the attack. You don't need to detect everything at once: prioritise techniques common across attackers that target your sector.

## Indicators of compromise

**IOCs** are concrete artefacts: file hashes, IP addresses, domains, URLs, email senders. They're easy to search for and useful for scoping ("which hosts contacted this domain?"), but attackers change them cheaply.

**Indicators of attack** or **behaviours** (TTPs: tactics, techniques and procedures) describe what the attacker does: "Office application spawning PowerShell with an encoded command". They're harder to evade.

## The pyramid of pain

David Bianco's pyramid ranks indicators by how much pain it causes the attacker when you detect them:

```text
             TTPs              <- tough: attacker must change how they operate
           Tools               <- challenging
     Network/host artefacts    <- annoying
        Domain names           <- simple
        IP addresses           <- easy
        Hash values            <- trivial: recompile and the hash changes
```

Detections high on the pyramid last longer. IOC feeds are still useful, but a SOC that only matches hashes and IPs will be bypassed.

## Using threat intelligence

- **Strategic**: which actors target your industry and why (for management).
- **Operational**: campaigns and techniques in use now (for prioritising detections).
- **Tactical**: IOCs to block and hunt for (for SIEM and EDR).

Sources: vendor reports, government advisories (CISA, national CERTs such as НКЦКИ/GOV-CERT.RU in Russia), ISACs, open feeds (abuse.ch), and your own incidents (the most relevant intelligence you have). Formats such as **STIX/TAXII** share it between tools; **MISP** is a common open-source platform. Always ask: is this relevant to us, and what will we do with it?

## Common mistakes

- **Feeds with thousands of stale IOCs** generating false positives.
- **Treating ATT&CK as a checklist** to cover every cell.
- **Detecting only hashes and IPs.**
- **Intelligence with no action**: reports read and filed.

## Try it

Map these to ATT&CK tactics: (a) attacker runs `net group "Domain Admins" /domain`; (b) creates a registry Run key; (c) uses `rclone` to copy files to cloud storage.

Possible answer: (a) Discovery (T1069.002 Domain Groups); (b) Persistence (T1547.001 Registry Run Keys); (c) Exfiltration (T1567.002 Exfiltration to Cloud Storage).

## Summary

- ATT&CK describes attacker behaviour as tactics (goals) and techniques (methods) with IDs.
- IOCs are easy to use but easy for attackers to change; behaviours (TTPs) sit at the top of the pyramid of pain.
- Use relevant strategic, operational and tactical intelligence to prioritise detections, and act on it.

## Key terms

- **MITRE ATT&CK:** A knowledge base of adversary tactics and techniques.
- **Tactic / technique:** The attacker's goal / the method used.
- **IOC:** Indicator of compromise, such as a hash or domain.
- **TTPs:** Tactics, techniques and procedures.
- **Pyramid of pain:** A model ranking indicators by attacker cost to change.
- **STIX/TAXII:** Standards for sharing threat intelligence.
