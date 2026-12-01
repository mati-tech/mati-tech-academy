---
title: Updates and hardening
module: 3
position: 2
minutes: 30
objectives:
  - Explain vulnerabilities, CVE identifiers and CVSS severity scores
  - Describe a patch management process and why end-of-life software is dangerous
  - Reduce a system's attack surface by removing and disabling what isn't needed
  - Apply a hardening checklist to a computer or server
skills: [system-network-defense]
sources:
  - title: "CVE Program: About"
    url: https://www.cve.org/About/Overview
  - title: "FIRST: CVSS v4.0 Specification"
    url: https://www.first.org/cvss/v4.0/specification-document
  - title: "CISA Known Exploited Vulnerabilities Catalog"
    url: https://www.cisa.gov/known-exploited-vulnerabilities-catalog
  - title: "CIS Benchmarks"
    url: https://www.cisecurity.org/cis-benchmarks
  - title: "Ubuntu Server documentation: Automatic updates"
    url: https://ubuntu.com/server/docs/how-to/software/automatic-updates/
---

## Why this matters

Many serious breaches don't use clever new techniques. They use a vulnerability that was publicly known, with a fix available, sometimes for months or years, on a system nobody had updated. Attackers scan for these systems automatically within days, sometimes hours, of a vulnerability becoming public. Keeping software up to date and switching off what you don't need are unglamorous, and they're among the most effective things you can do.

## Vulnerabilities have names and scores

When a security flaw is found in software, it usually gets:

- a **CVE identifier** (Common Vulnerabilities and Exposures), such as `CVE-2021-44228`, a unique name so everyone talks about the same flaw;
- a **CVSS score** (Common Vulnerability Scoring System) from 0 to 10, describing how severe it is:

| CVSS score | Severity |
| --- | --- |
| 0.1–3.9 | Low |
| 4.0–6.9 | Medium |
| 7.0–8.9 | High |
| 9.0–10.0 | Critical |

`CVE-2021-44228`, known as **Log4Shell**, was a flaw in Log4j, a logging library used inside countless Java applications. It scored 10.0: an attacker could run their own code on a server just by getting it to log a specially crafted text. Many organisations spent weeks just finding everywhere the library was used, which is why knowing your software (an inventory) matters.

Severity isn't everything. A "high" flaw that attackers are **actively exploiting** is more urgent than a "critical" one nobody has used yet. The US agency CISA publishes a **Known Exploited Vulnerabilities (KEV) catalog** for exactly this reason: if it's on the list and you run it, patch now.

## Patch management

A **patch** is an update that fixes a flaw. Organisations handle them with a repeatable process:

1. **Inventory:** know every device, operating system, application and library you run.
2. **Monitor:** follow security announcements from your vendors and sources like the KEV catalog.
3. **Prioritise:** internet-facing systems and actively exploited flaws first.
4. **Test:** try important patches on a test system or a small group first.
5. **Deploy:** roll out, ideally automatically.
6. **Verify:** confirm the patch is installed everywhere.

At home and for most laptops and phones: **turn on automatic updates**, and restart when asked.

On Ubuntu, the `unattended-upgrades` package installs security updates automatically; it's usually installed already on servers. To check or turn it on:

```bash
sudo apt install unattended-upgrades
sudo dpkg-reconfigure --priority=low unattended-upgrades
```

### End of life

When software reaches **end of life (EOL)**, the vendor stops releasing security fixes. Every flaw found afterwards stays open forever. Examples: Windows 10's regular support ended in October 2025, and each Ubuntu release has a fixed support period (LTS releases get 5 years of standard support). Plan upgrades **before** the date, and treat any EOL system that must stay running as high-risk: isolate it in its own network segment.

## Hardening: shrink the attack surface

The **attack surface** is everything an attacker could try to use: open ports, running services, installed software, user accounts, enabled features. **Hardening** means making it as small as possible, and configuring what remains securely.

| Area | Hardening steps |
| --- | --- |
| Software | Uninstall what you don't use; every program is something more to patch |
| Services and ports | Stop and disable unused services (`sudo systemctl disable --now <service>`); check with `ss -tulpn` |
| Accounts | Remove or disable unused accounts; no shared accounts; daily work as a normal user, admin only when needed (`sudo`) |
| Default settings | Change default passwords on every device (routers, cameras, printers); turn off features you don't use |
| Remote access | SSH with keys only, no root login (Linux course); no remote desktop open to the internet |
| Firewall | Default deny incoming, allow only needed ports (last lesson) |
| Encryption | Full-disk encryption on laptops: BitLocker (Windows), FileVault (macOS), LUKS (Linux) |
| Malware protection | Keep the built-in protection on (Microsoft Defender on Windows); don't install software from untrusted sources |
| Backups | Regular, automatic, at least one copy offline or unchangeable, restores tested |

You don't have to invent these lists. The **CIS Benchmarks** from the Center for Internet Security are free, detailed, consensus-based hardening guides for operating systems, cloud platforms, browsers and more, and many organisations use them as their standard.

> [!TIP]
> Change one thing at a time and test after each change, especially on servers. A hardening step that breaks the service is a step that gets undone.

## Try it

1. Look up `CVE-2021-44228` on cve.org. What software is affected, and what's the CVSS score?
2. Open the CISA KEV catalog and find two entries for software you use (a browser, an operating system or a phone).
3. On your own computer: check that automatic updates are on, find any software you no longer use and uninstall it, and check whether full-disk encryption is on.
4. On a Linux VM, list the running services (`systemctl list-units --type=service --state=running`) and the listening ports (`sudo ss -tulpn`). Which could you disable?
5. Which operating systems and apps you use will reach end of life in the next two years?

## Summary

- Vulnerabilities get CVE names and CVSS scores (0–10); actively exploited ones (CISA KEV) come first.
- Patch management: inventory, monitor, prioritise, test, deploy, verify. Turn on automatic updates.
- End-of-life software gets no more fixes: upgrade in time, or isolate it.
- Hardening shrinks the attack surface: remove software, disable services, lock down accounts and defaults, encrypt disks, keep backups. CIS Benchmarks give detailed checklists.

## Key terms

- **CVE:** A unique identifier for a publicly known vulnerability.
- **CVSS:** A scoring system that rates vulnerability severity from 0 to 10.
- **Patch:** A software update that fixes a flaw.
- **End of life (EOL):** When a product stops receiving security updates.
- **Attack surface:** All the points where an attacker could try to get into a system.
- **Hardening:** Reducing the attack surface and configuring a system securely.
