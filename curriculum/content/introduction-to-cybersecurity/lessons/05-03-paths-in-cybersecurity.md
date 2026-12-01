---
title: Paths in cybersecurity
module: 5
position: 3
minutes: 25
objectives:
  - Compare defensive, offensive and governance roles in cybersecurity
  - Describe the skills and typical first steps for each path
  - Name entry-level certifications and legal ways to practise
  - Explain the ethics of security work, including responsible disclosure
skills: [security-principles]
sources:
  - title: "NIST NICE Framework (SP 800-181 Rev. 1)"
    url: https://www.nist.gov/itl/applied-cybersecurity/nice/nice-framework-resource-center
  - title: "picoCTF (Carnegie Mellon University)"
    url: https://picoctf.org/
  - title: "OWASP Juice Shop"
    url: https://owasp.org/www-project-juice-shop/
  - title: "ISO/IEC 29147: Vulnerability disclosure"
    url: https://www.iso.org/standard/72311.html
---

## Why this matters

Cybersecurity isn't one job. It includes people watching alerts at night, people breaking into systems (with permission), developers who make software safe, investigators, auditors and architects. They need different skills and suit different personalities. This lesson maps the field, so you can pick a direction and know what to learn next.

## Three broad directions

Security teams are often described by colour:

| Team | Does | Typical roles |
| --- | --- | --- |
| **Blue** (defence) | Protects, detects and responds | SOC analyst, incident responder, security engineer, cloud security engineer |
| **Red** (offence) | Attacks systems, with permission, to find weaknesses before criminals do | Penetration tester, red team operator, application security tester |
| **Purple** | Red and blue working together to improve detection | Detection engineer |

Alongside them, **governance, risk and compliance (GRC)** turns security into policies, risk decisions and audits, and **security architects** design secure systems from the start.

## Common roles

| Role | What the work looks like | Builds on |
| --- | --- | --- |
| **SOC analyst** | Triage alerts, investigate suspicious activity, escalate incidents; often shifts. A common entry role | Networking, logs, Linux and Windows, curiosity |
| **Incident responder / forensic analyst** | Investigate incidents, collect and analyse evidence, lead recovery | SOC experience, operating system internals, calm under pressure |
| **Penetration tester** | Test systems and apps against an agreed scope, write reports with fixes | Networking, web technologies, scripting, Linux, clear writing |
| **Application security engineer** | Threat models, code review, security testing in CI, helping developers fix flaws | Software development (Python, web, SQL) plus everything in module 4 |
| **Cloud security engineer** | Secure cloud accounts, identities, networks and configurations | Linux, networking, a cloud platform, infrastructure as code |
| **GRC analyst** | Risk assessments, policies, audits against standards (ISO/IEC 27001, NIST CSF), awareness training | Understanding of business and regulations, writing, the CIA triad and risk |

The NIST **NICE Framework** describes cybersecurity work as tasks, knowledge and skills, and many employers and courses use it to describe roles; it's a useful map when comparing job descriptions.

If you're already a developer, application security is a natural path: secure code is your existing job done more deliberately. If you like networks and systems, the SOC is the classic way in.

## Certifications

Certifications don't replace skills, but they help with first jobs and give structure to learning. Common steps:

| Level | Examples |
| --- | --- |
| Entry | ISC2 Certified in Cybersecurity (CC), CompTIA Security+ |
| Next steps, defensive | CompTIA CySA+, vendor cloud security certifications |
| Next steps, offensive | Hands-on exams such as OffSec's OSCP |
| Experienced professionals | CISSP (requires several years of work experience), CISM for management |

Check current prices, requirements and recognition in your country before choosing; they change.

## Practising legally

Security skills need practice, and there are many ways to do it **without breaking the law**:

- **Capture the flag (CTF)** competitions and puzzles, such as **picoCTF** from Carnegie Mellon University, which is free and aimed at beginners.
- **Learning platforms** with legal practice machines, such as TryHackMe and Hack The Box.
- **Deliberately vulnerable apps** you run on your own computer, such as **OWASP Juice Shop**.
- **Your own lab**: virtual machines like the one you hardened in the last lesson, attacked and defended by you.
- **Bug bounty programs**, where companies invite testing within published rules and pay for valid reports. Read the scope carefully: anything outside it is off limits.
- **Building things**: write the tools from this course (log scanners, password checkers) properly, and publish them on GitHub as a portfolio.

## Ethics

Security professionals are trusted with powerful knowledge and access. The rules:

- **Permission first, always**: written authorisation that states what may be tested and how. Good intentions are not a defence.
- **Do no harm**: avoid damaging data or disrupting services, even during authorised tests.
- **Respect privacy**: if you see personal data during work, use only what you need and protect it.
- **Responsible (coordinated) disclosure**: if you find a vulnerability, report it privately to the owner (many sites publish a `security.txt` file or a vulnerability disclosure policy), give them reasonable time to fix it, and don't publish details before a fix is available. ISO/IEC 29147 describes how organisations should receive such reports.

## Your next steps

From this Academy, a sensible order:

1. The foundations you've seen referenced: Computer Fundamentals, Networking, Linux, Python, Web Foundations and SQL.
2. This course's labs, done properly, with write-ups.
3. One direction: blue (log analysis, a SIEM, Windows security), red (web application testing in Juice Shop, CTFs) or AppSec (secure coding, CI security tools).
4. A first certification and a small public portfolio.

## Try it

1. Read three real job adverts for entry-level security roles. List the skills they ask for and mark the ones you already have.
2. Which role in the table suits you best, and why? Which course or skill would you learn next for it?
3. Create a picoCTF account and solve two beginner challenges.
4. Look for a `/.well-known/security.txt` file on a large website you use (just open it in your browser). What does it tell security researchers?

## Summary

- Blue teams defend, red teams attack with permission, purple teams combine them; GRC and architecture complete the field.
- Common entry points: SOC analyst for systems people, application security for developers.
- Entry certifications include ISC2 CC and CompTIA Security+; skills and a portfolio matter most.
- Practise legally: CTFs, learning platforms, vulnerable apps, your own lab, in-scope bug bounties.
- Ethics: permission first, do no harm, respect privacy, disclose responsibly.

## Key terms

- **Blue team:** Defenders who protect, detect and respond.
- **Red team:** Authorised attackers who test defences.
- **Penetration test:** An authorised, scoped attempt to find and exploit weaknesses.
- **GRC:** Governance, risk and compliance.
- **CTF:** Capture the flag, a security competition with legal challenges.
- **Responsible disclosure:** Privately reporting a vulnerability to its owner and allowing time to fix it.
