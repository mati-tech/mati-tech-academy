---
title: Security and compliance by design
module: 4
position: 1
minutes: 35
objectives:
  - Threat-model a solution
  - Design identity and data protection
  - Meet compliance and data residency needs
skills: [solution-quality-tradeoffs]
sources:
  - title: "OWASP Threat Modeling Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html
  - title: "NIST SP 800-207: Zero Trust Architecture"
    url: https://csrc.nist.gov/pubs/sp/800/207/final
  - title: "AWS Well-Architected: Security pillar"
    url: https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/welcome.html
---

## Why this matters

Security added after the design is expensive and incomplete: data already flows through the wrong places, identities are scattered, and compliance requirements (where data may be stored, who may see it) contradict the architecture. The architect is in the best position to make secure choices cheaply: at design time, most security is simply good structure.

## Threat modelling a solution

Draw a **data flow diagram** (users, services, data stores, external systems, and the **trust boundaries** between them) and ask four questions (Shostack's framework): what are we building, what can go wrong, what will we do about it, did we do a good job? **STRIDE** helps with the second:

| Threat | Question at each element and flow | Typical design response |
|---|---|---|
| **S**poofing | Can someone pretend to be a user or service? | Strong authentication (SSO, MFA, mTLS between services) |
| **T**ampering | Can data be modified in transit or at rest? | TLS, signed messages, integrity checks, least-privilege write access |
| **R**epudiation | Can someone deny an action? | Audit logs with identity and time, tamper-resistant storage |
| **I**nformation disclosure | Can data leak? | Encryption, access control, data minimisation, masking in non-production |
| **D**enial of service | Can the service be overwhelmed? | Rate limiting, autoscaling, CDN/DDoS protection, quotas |
| **E**levation of privilege | Can someone gain more rights? | Authorisation checks on every request, least privilege, isolation |

Focus on trust boundaries (internet to DMZ, app to database, your system to suppliers) and the most valuable data.

## Design principles

- **Identity at the centre**: one identity provider for staff (SSO with MFA) and a customer identity solution for users; service identities (workload identity, managed identities) instead of shared secrets; authorisation designed explicitly (roles, attributes, tenant isolation).
- **Zero trust**: no implicit trust from network location; authenticate and authorise every request, segment networks, and assume breach.
- **Data protection**: classify data; minimise what you collect; encrypt in transit and at rest with managed keys (and customer-managed keys where needed); tokenise payment data; mask personal data outside production.
- **Secrets management** in a vault, never in code or images.
- **Secure defaults and paved roads** (GRC course lesson 5.3); logging and monitoring designed in.
- **Supply chain**: dependency scanning, SBOMs, trusted images.

## Compliance and residency as design inputs

Requirements like "personal data of Russian citizens recorded and stored in Russia" (152-FZ), "card data not stored" (PCI DSS scope), "health data with special protection", GDPR transfer restrictions, or sector requirements (financial regulators, critical infrastructure) shape where components run and how data flows. Identify them in the requirements phase (lesson 1.2), place data stores accordingly (for example primary customer database in a Russian region, analytics on anonymised data), and keep a data flow inventory that shows auditors where each category of data goes.

## Common mistakes

- **No threat model** for internet-facing or sensitive systems.
- **Shared service accounts and secrets** in configuration files.
- **Flat networks** with full trust inside.
- **Copies of production personal data** in test environments.
- **Data residency discovered late**, after choosing a foreign SaaS or region.

## Try it

Threat-model the key flow of a telemedicine app: patients book video consultations, upload documents, and doctors write prescriptions.

Possible answer: elements: patient app, doctor web app, API, video service (third party), document storage, database, e-prescription integration. Threats and responses: spoofed doctor accounts (SSO with MFA and strong verification for doctors), patient account takeover (MFA option, risk-based login), tampering with prescriptions (signed records, audit trail, restricted write access), disclosure of health data (encryption, per-patient authorisation checks to prevent IDOR, video provider with end-to-end encryption and appropriate data location, minimal retention), DoS (rate limits, CDN), privilege escalation (role checks server-side). Compliance: health data as a special category, localisation of patient data, consent, logging of access to records.

## Summary

- Threat-model solutions with data flow diagrams, trust boundaries and STRIDE, focusing on valuable data and boundaries.
- Design around identity, zero trust, data protection, secrets management, secure defaults, logging and supply chain security.
- Treat compliance and data residency as design inputs that decide where data lives and how it flows.

## Key terms

- **Threat model:** A structured analysis of what can go wrong and how to address it.
- **Trust boundary:** Where data or control passes between different levels of trust.
- **STRIDE:** Spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege.
- **Zero trust:** Never trusting by network location; always verifying.
- **Tokenisation:** Replacing sensitive data with non-sensitive tokens.
- **Data residency:** Requirements about where data is stored and processed.
