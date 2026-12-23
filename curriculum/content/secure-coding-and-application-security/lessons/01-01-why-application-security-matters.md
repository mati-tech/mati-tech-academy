---
title: Why application security matters
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain how application flaws lead to breaches
  - Describe the OWASP Top 10
  - Use OWASP ASVS as a requirements checklist
skills: [application-security]
sources:
  - title: "OWASP Top 10"
    url: https://owasp.org/www-project-top-ten/
  - title: "OWASP Application Security Verification Standard"
    url: https://owasp.org/www-project-application-security-verification-standard/
  - title: "Verizon Data Breach Investigations Report"
    url: https://www.verizon.com/business/resources/reports/dbir/
---

## Why this matters

Firewalls and antivirus can't protect an application that hands its data to anyone who asks the right way. Web applications and APIs are among the most common entry points in breaches (the yearly Verizon DBIR consistently lists web applications and stolen credentials among the top attack vectors). Most of these flaws are created by developers, which also means developers are the best placed to prevent them, cheaply, while writing the code.

## How application flaws become breaches

A few real-world patterns:

- An API returns `/api/orders/1043` to any logged-in user who changes the number: **broken access control** exposes every customer's orders.
- A search field builds SQL by string concatenation: **SQL injection** dumps the user table.
- A developer commits a cloud key to a public repository: bots find it within minutes and start crypto-mining on the company's account.
- A library deep in the dependency tree has a remote code execution flaw (Log4Shell, 2021): every application using it is exposed.

Fixing a flaw in design or code review costs minutes; after a breach it costs incident response, fines (GDPR, 152-FZ in Russia), lost customers and reputation.

## The OWASP Top 10

The **OWASP Top 10** (2021 edition) lists the most critical web application risk categories:

| # | Category | Example |
|---|---|---|
| A01 | Broken access control | Changing an ID in the URL reveals another user's data |
| A02 | Cryptographic failures | Passwords hashed with MD5; data sent without TLS |
| A03 | Injection (including XSS) | SQL injection, command injection, cross-site scripting |
| A04 | Insecure design | No rate limit on password reset; missing threat model |
| A05 | Security misconfiguration | Debug mode in production; default credentials |
| A06 | Vulnerable and outdated components | Unpatched libraries |
| A07 | Identification and authentication failures | Weak session handling, credential stuffing |
| A08 | Software and data integrity failures | Unsafe deserialisation, unsigned updates, CI/CD compromise |
| A09 | Security logging and monitoring failures | Attacks go unnoticed |
| A10 | Server-side request forgery | The server fetches attacker-chosen internal URLs |

OWASP updates the list every few years; a newer edition may reorder categories, but the underlying flaws are stable. There are also Top 10 lists for APIs, mobile and LLM applications.

## From awareness to requirements: ASVS

The Top 10 is an awareness document, not a checklist. The **Application Security Verification Standard** (ASVS) gives testable requirements grouped by area (authentication, session management, access control, validation, cryptography, logging...) at three levels:

- **Level 1**: basic, for all applications, mostly testable from outside.
- **Level 2**: for applications handling sensitive data (most business apps).
- **Level 3**: for critical applications (banking, healthcare, infrastructure).

Teams pick a level, turn relevant requirements into user stories and acceptance criteria, and verify them in reviews and tests. The OWASP **Cheat Sheet Series** explains how to implement each area.

## Security as part of development

This course follows the idea of a **secure development lifecycle**: think about threats during design (module 1), write code that resists common attacks (modules 2–5), and test and monitor continuously (module 6). Security isn't a separate phase at the end; it's a quality attribute like performance or correctness.

## Common mistakes

- **"We're too small to be a target"**: most attacks are automated and indiscriminate.
- **Treating the Top 10 as a complete checklist.**
- **Relying on a pre-release penetration test** to find everything.
- **Security only at the perimeter** (a WAF in front of vulnerable code).
- **Assuming the framework handles it all**: frameworks help, but misuse is easy.

## Try it

Your team is starting an online clinic booking system (patients book appointments, doctors see medical notes). Which ASVS level would you choose and why, and name three Top 10 risks to discuss first.

Possible answer: Level 2 at least (sensitive health data; Level 3 for the parts handling medical records if regulation or risk demands it). First risks: broken access control (patients must see only their own bookings and notes; doctors only their patients), authentication failures (account takeover via credential stuffing; add MFA for doctors), and cryptographic failures (TLS everywhere, encryption of medical data at rest, proper password hashing), plus logging for audit trails.

## Summary

- Application flaws are a leading cause of breaches, and developers are best placed to prevent them early and cheaply.
- The OWASP Top 10 describes the most critical web risk categories; ASVS turns them into testable requirements at three levels.
- Security is built into the whole development lifecycle, not added at the end.

## Key terms

- **Application security:** Protecting software from threats through design, code and testing.
- **OWASP:** The Open Worldwide Application Security Project, a non-profit community.
- **OWASP Top 10:** A ranking of critical web application security risks.
- **ASVS:** OWASP's Application Security Verification Standard.
- **Secure development lifecycle (SDLC):** Integrating security into every development phase.
