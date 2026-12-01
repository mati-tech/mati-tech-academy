---
title: Why security matters
module: 1
position: 1
minutes: 25
objectives:
  - Define assets, threats, vulnerabilities and risk, and how they relate
  - Estimate risk from likelihood and impact, and name the four ways to treat it
  - Describe who attacks systems and why
  - Name the six functions of the NIST Cybersecurity Framework 2.0
  - Explain the legal and ethical rules for practising security skills
skills: [security-principles]
sources:
  - title: "NIST Cybersecurity Framework (CSF) 2.0"
    url: https://www.nist.gov/cyberframework
  - title: "NIST CSRC Glossary: risk, threat, vulnerability"
    url: https://csrc.nist.gov/glossary
  - title: "CISA: Cybersecurity Best Practices"
    url: https://www.cisa.gov/topics/cybersecurity-best-practices
---

## Why this matters

Hospitals have had to send ambulances elsewhere because ransomware locked their systems. Companies have lost millions to a single fake invoice email. Ordinary people lose savings to scams and accounts to stolen passwords every day. Cybersecurity is the work of preventing that, and noticing and recovering when prevention fails. Every IT job now includes some of it, and this course gives you the foundations, whether you'll become a security specialist or a developer, administrator or careful user.

> [!WARNING]
> Everything practical in this course happens on systems **you own** or have **written permission** to test. Scanning, probing or logging into other people's systems without permission is a crime in most countries, even "just to see" and even if nothing is damaged. Security skills are learned in your own labs.

## The core vocabulary

| Term | Meaning | Example |
| --- | --- | --- |
| **Asset** | Anything of value that needs protecting | Customer data, a web server, the company's reputation, your email account |
| **Threat** | Anything that could cause harm to an asset | A criminal group, a phishing email, a flood, an employee's mistake |
| **Vulnerability** | A weakness a threat can exploit | An unpatched server, a reused password, a door left unlocked |
| **Exploit** | A method or tool that takes advantage of a vulnerability | A program that abuses a known software bug |
| **Risk** | The chance of harm, and how bad it would be | "Customer data could leak because the server is unpatched" |
| **Control** | A measure that reduces risk | Updates, MFA, backups, training, a locked door |

They fit together like this: a **threat** exploits a **vulnerability** to harm an **asset**; **controls** reduce the **risk**. No vulnerability, or no threat, means little risk. A burglar (threat) is no risk to a safe with no weak points; an open window (vulnerability) is little risk on a desert island with no people.

## Measuring risk

A simple, widely used way to compare risks:

```text
risk = likelihood × impact
```

Rate both from 1 (low) to 5 (high) and multiply:

| Risk | Likelihood | Impact | Score |
| --- | --- | --- | --- |
| Staff accounts taken over by phishing | 4 | 4 | 16 |
| Laptop stolen with unencrypted customer files | 2 | 5 | 10 |
| Website defaced | 2 | 2 | 4 |

The scores tell you where to spend effort first. Once a risk is known, an organisation chooses how to **treat** it:

| Treatment | Meaning | Example |
| --- | --- | --- |
| **Mitigate** (reduce) | Add controls | Turn on MFA, encrypt laptops |
| **Transfer** | Let someone else carry part of it | Cyber insurance, a hosting provider that handles physical security |
| **Avoid** | Stop the risky activity | Stop storing card numbers; let a payment provider do it |
| **Accept** | Live with it, consciously | A low-score risk that would cost more to fix than to suffer |

Security is never "done" or "perfect"; it's about reducing risk to an acceptable level for a sensible cost.

## Who attacks, and why

| Attacker | Typical motive | Typical methods |
| --- | --- | --- |
| Cybercriminals | Money | Ransomware, fraud, stolen data for sale, phishing |
| Nation-state groups | Espionage, disruption | Long, quiet intrusions; attacks on infrastructure |
| Hacktivists | Publicity for a cause | Defacing websites, leaking data, overloading sites |
| Insiders | Revenge, money, or simply mistakes | Misusing their access; accidental leaks |
| Opportunists | Curiosity, fun, reputation | Ready-made tools against easy targets |

Most attacks are **not** targeted. Automated tools scan the whole internet for any server with a known weakness, and phishing emails go to millions of addresses. You don't need to be important to be attacked; you only need to be vulnerable. That's good news too: basic controls (updates, MFA, backups) stop most of these attacks.

## A framework for the whole job: NIST CSF 2.0

The US National Institute of Standards and Technology (NIST) publishes the **Cybersecurity Framework**, used by organisations around the world. Version 2.0, from 2024, groups all security work into six **functions**:

| Function | Question it answers | Examples |
| --- | --- | --- |
| **Govern** | Who decides, and what are the rules? | Security policy, roles, risk strategy |
| **Identify** | What do we have, and what are the risks? | Asset inventory, risk assessment |
| **Protect** | How do we prevent harm? | MFA, updates, encryption, training |
| **Detect** | How do we notice an attack? | Logging, monitoring, alerts |
| **Respond** | What do we do during an incident? | Incident response plan, communication |
| **Recover** | How do we get back to normal? | Restoring backups, lessons learned |

This course touches all six: risk and threat modeling (Identify), passwords, firewalls and secure code (Protect), logging (Detect), and incident response (Respond and Recover).

## Try it

1. List five assets in your own digital life (accounts, devices, files). For each, name one threat and one vulnerability.
2. Score three of those risks with likelihood × impact. Which is highest?
3. For your highest risk, choose a treatment (mitigate, transfer, avoid or accept) and one concrete control.
4. Which NIST CSF function does each of these belong to: making daily backups; restoring from a backup; reading the server logs every morning; writing a password policy?

## Summary

- Threats exploit vulnerabilities to harm assets; controls reduce risk.
- Risk ≈ likelihood × impact; treat it by mitigating, transferring, avoiding or accepting.
- Most attacks are automated and untargeted, so basic controls stop most of them.
- NIST CSF 2.0: Govern, Identify, Protect, Detect, Respond, Recover.
- Only practise on systems you own or have written permission to test.

## Key terms

- **Asset:** Something of value that needs protecting.
- **Threat:** Anything that could cause harm to an asset.
- **Vulnerability:** A weakness that a threat can exploit.
- **Risk:** The likelihood of harm combined with its impact.
- **Control:** A safeguard that reduces risk.
- **NIST CSF:** A framework that organises security work into six functions.
