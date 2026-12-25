---
title: Identity and access architecture
module: 2
position: 1
minutes: 40
objectives:
  - Design workforce, customer and workload identity
  - Choose federation and authorisation models
  - Protect privileged access
skills: [identity-data-protection-architecture]
sources:
  - title: "NIST SP 800-63-4: Digital identity guidelines"
    url: https://pages.nist.gov/800-63-4/
  - title: "Microsoft: Securing privileged access (enterprise access model)"
    url: https://learn.microsoft.com/en-us/security/privileged-access-workstations/overview
  - title: "SPIFFE: secure workload identity"
    url: https://spiffe.io/
---

## Why this matters

Attackers rarely break encryption; they log in. Stolen credentials and abused identities are behind a large share of breaches every year (Verizon's Data Breach Investigations Reports consistently put credential abuse among the top initial access vectors). Identity is the new perimeter: if your identity architecture is weak, network controls won't save you; if it's strong, many attacks fail at the first step.

## Three identity populations

| Population | Examples | Typical architecture |
|---|---|---|
| **Workforce** | Employees, contractors | Central identity provider (Entra ID, Okta, Keycloak, ALD Pro / FreeIPA / AD on-premises) with SSO, MFA, lifecycle from HR, conditional access |
| **Customers (CIAM)** | Shop customers, patients, citizens | Customer identity platform with self-registration, social or national ID login (for example Gosuslugi/ESIA in Russia), passkeys, account recovery, fraud protection, privacy consent |
| **Workloads** | Services, jobs, CI pipelines, devices | Workload identity (cloud managed identities, Kubernetes service accounts, SPIFFE/SPIRE certificates, mTLS) instead of long-lived secrets |

Design them separately: their risks, scale and user experience differ.

## Federation and authentication

- **SSO** through standard protocols: **SAML 2.0** (common in enterprise SaaS), **OpenID Connect** on top of **OAuth 2.0** (modern apps, mobile, APIs).
- **Phishing-resistant MFA** (FIDO2 security keys, passkeys, smart cards) for administrators at minimum and ideally everyone; OTP codes and push notifications can be phished or fatigued.
- **Lifecycle**: joiners, movers and leavers driven from HR; SCIM provisioning to apps; access removed automatically on exit.
- **Recovery** is part of authentication: weak account recovery (support resets a password after a phone call) undoes strong MFA.

## Authorisation models

- **RBAC** (roles): simple, auditable; risk of role explosion.
- **ABAC** (attributes: department, data classification, location, device state): flexible, policy-based.
- **ReBAC** (relationships: "user is editor of this document"; Google Zanzibar-style systems such as OpenFGA, SpiceDB): good for sharing and multi-tenant products.
- Centralise policy decisions where it helps (policy engines like OPA, Cedar), enforce in every service (complete mediation), and keep authorisation data close to the resources.

## Privileged access

Administrator accounts are the attacker's main goal. Design:

- **Separate admin accounts** from everyday ones; no email or browsing with admin accounts.
- **Tiering**: tier 0 (identity systems, domain controllers, key management), tier 1 (servers and applications), tier 2 (workstations); credentials of a higher tier are never used on a lower-tier system, so a compromised laptop doesn't expose domain admin credentials.
- **Privileged access workstations** (hardened devices) for tier 0 work.
- **Just-in-time and just-enough** elevation with approval and expiry (PIM/PAM tools), session recording for sensitive systems.
- **Break-glass accounts** for emergencies, monitored and tested.
- **Service accounts**: inventory them, minimise their rights, rotate or replace their secrets with workload identity.

## Common mistakes

- **Several unconnected identity stores**, so leavers keep access.
- **SMS or OTP MFA for administrators.**
- **Long-lived API keys** in code and configuration.
- **Domain admins logging on to workstations.**
- **Weak account recovery** bypassing MFA.

## Try it

A company has on-premises AD, 40 SaaS apps (some with local passwords), and services in the cloud using static access keys. Propose an identity architecture.

Possible answer: one workforce identity provider federated with AD (or cloud-native), SSO for all 40 SaaS apps via SAML/OIDC with SCIM provisioning (remove local passwords); phishing-resistant MFA for admins first, then everyone; conditional access based on device compliance; HR-driven lifecycle. Privileged access: separate admin accounts, tiered model, PAWs for tier 0, just-in-time elevation. Workloads: replace static cloud keys with managed identities/role assumption and short-lived tokens; secrets in a vault for what remains; inventory and owners for every service account.

## Summary

- Design workforce, customer and workload identity separately, with central providers, standard federation and workload identity instead of secrets.
- Use phishing-resistant MFA, HR-driven lifecycle, strong recovery, and an authorisation model (RBAC, ABAC, ReBAC) enforced on every request.
- Protect privileged access with separate accounts, tiering, PAWs, just-in-time elevation, break-glass accounts and managed service accounts.

## Key terms

- **Identity provider (IdP):** The system that authenticates users and issues assertions or tokens.
- **Federation:** Trusting another system's authentication (SAML, OIDC).
- **CIAM:** Customer identity and access management.
- **Workload identity:** Identities for services and machines.
- **Tiering:** Separating administrative privilege levels.
- **Just-in-time access:** Temporary elevation granted when needed.
