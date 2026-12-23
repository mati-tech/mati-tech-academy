---
title: Threat modelling
module: 1
position: 2
minutes: 30
objectives:
  - Draw data-flow diagrams with trust boundaries
  - Apply STRIDE to find threats
  - Prioritise and track mitigations
skills: [secure-sdlc-devsecops]
sources:
  - title: "OWASP Threat Modeling Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html
  - title: "Threat Modeling Manifesto"
    url: https://www.threatmodelingmanifesto.org/
  - title: "OWASP Threat Dragon"
    url: https://owasp.org/www-project-threat-dragon/
---

## Why this matters

You can't defend against threats you haven't thought of. **Threat modelling** is a structured way to ask "what can go wrong?" while the design is still cheap to change. A one-hour session with a whiteboard often finds the issues that would otherwise appear in a penetration test months later, or in a breach.

## Four questions

The Threat Modeling Manifesto summarises the process as four questions:

1. **What are we working on?** (a model of the system)
2. **What can go wrong?** (threats)
3. **What are we going to do about it?** (mitigations)
4. **Did we do a good enough job?** (review and validation)

## Data-flow diagrams and trust boundaries

A **data-flow diagram** (DFD) shows external entities (users, partner systems), processes (your services), data stores (databases, queues, buckets) and data flows between them. **Trust boundaries** mark where data crosses from less trusted to more trusted zones: the internet to your API, your API to a third-party service, a user's browser to your server. Most threats concentrate at boundaries.

```text
 [Patient browser] ──HTTPS──►║ (API gateway) ──► (Booking service) ──► [(Bookings DB)]
                             ║        │                  │
 [Doctor app] ─────HTTPS────►║        ▼                  ▼
                             ║  (Auth service) ──► [(Users DB)]      (Notification worker) ──► [SMS provider]
                     internet ║ trust boundary
```

## STRIDE

**STRIDE** (from Microsoft) is a mnemonic for threat categories, each violating a security property:

| Threat | Violates | Example in the booking system | Typical mitigation |
|---|---|---|---|
| **S**poofing | Authentication | Attacker logs in as a doctor with stolen credentials | MFA, strong session management |
| **T**ampering | Integrity | Modifying the appointment time in a request | Server-side validation, signed data |
| **R**epudiation | Non-repudiation | A doctor denies changing a medical note | Audit logs with user and time |
| **I**nformation disclosure | Confidentiality | Patient A reads patient B's notes via IDOR | Object-level access checks, encryption |
| **D**enial of service | Availability | Bots flood the booking endpoint | Rate limits, quotas, caching |
| **E**levation of privilege | Authorisation | Patient calls the admin API | Role checks on every endpoint |

Walk through each element and flow of the DFD, especially at trust boundaries, and ask which STRIDE threats apply.

## Prioritising and tracking

Not every threat needs the same attention. Rate them by **likelihood and impact** (a simple high/medium/low matrix, or scoring systems like DREAD or CVSS for vulnerabilities), then decide for each: **mitigate**, **accept** (documented, with an owner), **transfer** (insurance, a provider's responsibility) or **avoid** (remove the feature). Record threats and mitigations as tickets in the backlog, so they're implemented and tested like any other requirement, and revisit the model when the design changes.

Tools such as OWASP Threat Dragon and Microsoft Threat Modeling Tool help draw DFDs and list threats; a whiteboard and a spreadsheet work too.

## Other approaches

- **Attack trees**: a goal ("read another patient's notes") at the root, ways to achieve it as branches.
- **Abuse cases**: user stories from the attacker's point of view ("As an attacker, I want to enumerate booking IDs...").
- **LINDDUN** for privacy threats; **PASTA** for a risk-centric process.
- **MITRE ATT&CK** for thinking about attacker techniques in operations.

## Common mistakes

- **Modelling once and never again** as the system evolves.
- **Diagrams too detailed** to discuss in an hour, or so vague they hide boundaries.
- **Listing threats without owners or tickets.**
- **Security team only**: developers and product owners must take part.
- **Ignoring third parties** (SMS providers, payment gateways, libraries).

## Try it

Apply STRIDE to the "password reset" flow: the user enters an email, receives a link with a token, and sets a new password.

Possible answer: Spoofing: attacker requests resets for victims and guesses tokens → long random single-use tokens with short expiry. Tampering: changing the user ID in the reset request → bind the token to the account server-side. Repudiation: disputes about who changed the password → log resets with IP and time and notify the user. Information disclosure: the response reveals whether an email is registered → identical responses for all inputs; tokens leaking via Referer headers or logs → avoid third-party resources on the reset page and don't log tokens. DoS: flooding a victim's inbox → rate limit per account and IP. Elevation: resetting an admin's password without MFA → require MFA or extra verification for privileged accounts.

## Summary

- Threat modelling answers four questions: what we're building, what can go wrong, what we'll do, and whether it's enough.
- Data-flow diagrams with trust boundaries plus STRIDE give a systematic way to find threats.
- Prioritise by likelihood and impact, track mitigations as backlog items, and update the model as the system changes.

## Key terms

- **Threat model:** A structured analysis of threats to a system.
- **Data-flow diagram:** A diagram of entities, processes, stores and flows.
- **Trust boundary:** A line where data moves between different trust levels.
- **STRIDE:** Spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege.
- **Attack tree:** A tree of ways to reach an attacker's goal.
- **Risk acceptance:** A documented decision not to mitigate a threat.
