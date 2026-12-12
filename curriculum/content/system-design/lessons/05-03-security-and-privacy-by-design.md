---
title: Security and privacy by design
module: 5
position: 3
minutes: 30
objectives:
  - Design authentication and authorisation for users and services
  - Protect data in transit and at rest and manage secrets
  - Reduce attack surface with network design and least privilege
  - Build privacy and abuse prevention into the architecture
skills: [system-design-fundamentals]
sources:
  - title: "OWASP Top 10"
    url: https://owasp.org/www-project-top-ten/
  - title: "OWASP Threat Modeling Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html
  - title: "NIST SP 800-207: Zero Trust Architecture"
    url: https://csrc.nist.gov/pubs/sp/800/207/final
---

## Why this matters

Security added at the end is expensive and incomplete; a design that puts the database on the public internet, shares one admin key between all services, or logs passwords can't be fixed with a patch. Good system design makes the secure path the default: who can talk to what, where secrets live, what's encrypted and what personal data is even collected.

## Threat modelling, briefly

For each design, ask (STRIDE is a handy checklist):

1. **What are we protecting?** Personal data, money, availability, reputation.
2. **Who might attack, and how?** Spoofing identities, tampering with data, repudiation, information disclosure, denial of service, elevation of privilege.
3. **What do we do about it?** Controls in the design.
4. **Did we do a good job?** Review and test.

Draw **trust boundaries** on the diagram: internet → edge, edge → services, services → databases, your system → third parties.

## Identity and access

- **Users:** use a proven identity provider or library (OIDC/OAuth 2.0: Keycloak, Auth0, Entra ID, Cognito, or a mature framework), MFA for sensitive actions and admins, passkeys where possible. Don't invent token or password schemes.
- **Authorisation** checked on **every request in the service that owns the data** ("may user 42 read order 9001?"), not only in the UI or gateway. Broken access control is OWASP's number-one risk.
- **Services:** each service has its own identity (mTLS certificates via a service mesh, workload identity, short-lived tokens) and least-privilege permissions. No shared "god" credentials.
- **Admins:** separate admin interfaces, MFA, just-in-time access, full audit logs.

## Protecting data

- **In transit:** TLS everywhere, including inside the network (zero trust: don't assume the internal network is safe).
- **At rest:** encrypted disks and databases (usually one setting in managed services), keys in a **KMS**; extra field-level encryption for very sensitive data (national ID numbers, health data).
- **Secrets:** in a secrets manager (Vault, AWS Secrets Manager, Azure Key Vault), injected at runtime, rotated; never in code, images or logs.
- **Backups** encrypted and access-controlled like production.

## Network design

```text
internet ─► CDN/WAF ─► load balancer (public subnet) ─► app services (private subnets) ─► databases (isolated subnets, no internet)
                                                         └─► egress through NAT/proxy with allow-lists
```

Only the edge is public; databases and internal services aren't reachable from the internet; admin access through VPN/zero-trust access, not open SSH or RDP. Limit outbound traffic too, which stops data exfiltration and server-side request forgery from reaching internal metadata endpoints.

## Application security built into the design

- Validate input at boundaries; parameterised queries; output encoding; safe file upload handling (type checks, scanning, separate domain for user content).
- Rate limits and bot protection on login, sign-up, password reset, SMS and search (lesson 5.2).
- Dependency and image scanning in CI; patching as a routine.
- Security events in logs (sign-ins, permission changes) sent to monitoring and alerting.

## Privacy by design

- **Collect less:** don't store data you don't need; drop or aggregate it when no longer needed (retention policies).
- **Pseudonymise** analytics data; restrict who can see personal data; log access to it.
- **Data residency:** some countries require data about their citizens to be stored locally (Russia's personal data law, the EU GDPR's transfer rules); design region placement accordingly.
- **User rights:** export and deletion of a user's data across all stores, including backups' retention and derived stores (search, analytics). Hard to add later; design the data flows to support it.

## Common mistakes

- **Authorisation only in the frontend.**
- **Databases reachable from the internet**, or one shared admin credential.
- **Secrets in environment files committed to Git.**
- **Collecting personal data "just in case"** and keeping it forever.

## Try it

1. In a design for a clinic booking system, list the trust boundaries and one control at each.
2. A user asks to delete their account. Which parts of a typical system must the design handle?

Possible answers: 1. Internet → edge (TLS, WAF, rate limits); edge → API (authentication with OIDC, MFA for staff); API → data (per-request authorisation: patients see only their bookings, doctors their patients; encrypted database in an isolated subnet); system → SMS/email provider (scoped API keys in a secrets manager); staff admin interface (separate, MFA, audit logs). 2. The main database records, files in object storage, caches, search indexes, analytics copies, logs containing personal data (retention), third-party processors (email, SMS, payment providers), and backups (deleted when they expire, documented).

## Summary

- Threat-model each design and mark trust boundaries.
- Use proven identity providers; authorise every request where data lives; give services their own least-privilege identities.
- Encrypt in transit and at rest, keep secrets in a manager, keep databases private and outbound traffic restricted.
- Build privacy in: collect less, restrict and log access, respect residency rules, support export and deletion.

## Key terms

- **Threat modelling:** Systematically identifying threats and controls for a design.
- **Trust boundary:** Where data or requests cross between levels of trust.
- **Zero trust:** Verifying every request regardless of network location.
- **mTLS:** Mutual TLS, where both sides authenticate with certificates.
- **KMS:** Key management service for encryption keys.
- **Data residency:** Requirements on where data is stored.
