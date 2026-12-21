---
title: Why identity matters
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain why identity is the main security boundary today
  - Describe the parts of an IAM system
  - Recognise IAM roles and responsibilities
skills: [identity-security-operations]
sources:
  - title: "Verizon Data Breach Investigations Report"
    url: https://www.verizon.com/business/resources/reports/dbir/
  - title: "NIST SP 800-207: Zero Trust Architecture"
    url: https://csrc.nist.gov/pubs/sp/800/207/final
  - title: "CISA: Identity, Credential and Access Management"
    url: https://www.cisa.gov/identity-credential-and-access-management
---

## Why this matters

Companies used to protect a network perimeter: a firewall around the office, with everything inside trusted. Today staff work from home, applications are SaaS, and servers live in the cloud. The thing that decides whether someone gets in is now their **identity**: a username, a password, a token, a key.

Attackers know this. Year after year, breach reports such as Verizon's DBIR find that stolen credentials and phishing are among the most common ways in. Logging in with a stolen password is easier than exploiting a vulnerability.

## What IAM covers

**Identity and access management (IAM)** is the set of processes and technologies that make sure the right people and machines have the right access to the right resources, at the right time, for the right reasons, and that you can prove it.

| Part | Question it answers | Examples |
|---|---|---|
| Identity store | Who exists? | Active Directory, Entra ID, LDAP, HR system |
| Authentication | Are you really who you claim? | Passwords, MFA, passkeys, certificates |
| Federation and SSO | Can one login work everywhere? | SAML, OpenID Connect |
| Authorisation | What are you allowed to do? | Roles, policies, permissions |
| Lifecycle and governance | Is access still correct? | Joiner–mover–leaver, access reviews |
| Privileged access | Who holds the keys to the kingdom? | Admin vaults, just-in-time access |
| Monitoring | Is anyone misusing identities? | Sign-in logs, alerts |

IAM covers **humans** (employees, contractors, customers) and **machines** (servers, services, scripts, IoT devices). In many companies machine identities outnumber humans many times over.

## Workforce and customer IAM

- **Workforce IAM**: employees and partners accessing internal systems. Priorities: security, compliance, productivity.
- **Customer IAM (CIAM)**: users of your product signing up and logging in. Priorities: smooth sign-up, social login, privacy, scaling to millions.

The technologies overlap (OIDC, MFA, passkeys) but the trade-offs differ.

## Who does IAM

- **IAM engineers** run identity providers, directories and integrations.
- **Developers** integrate applications correctly (and often get it wrong).
- **Security teams** set policy, monitor sign-ins and respond to compromises.
- **Managers and application owners** approve and review access.
- **Auditors** check that access is controlled, for standards such as ISO 27001, SOC 2 and PCI DSS.

## Common mistakes

- **Treating IAM as just a login page** rather than a lifecycle.
- **Forgetting machine identities** such as API keys and service accounts.
- **Building your own authentication** instead of using proven identity providers and libraries.
- **Trusting the internal network** because a user is "inside".

## Try it

List five identities that exist at a small online shop with ten staff, including at least two non-human ones, and say what each can access.

Possible answer: the owner (admin of everything); a support agent (orders and customer messages); a contractor developer (code repository, staging server); the payment service's API key (charge cards, nothing else); the backup script's service account (read databases, write to backup storage).

## Summary

- Identity, not the network, is now the main security boundary, and stolen credentials are a top attack vector.
- IAM covers identity stores, authentication, federation, authorisation, lifecycle, privileged access and monitoring.
- It applies to people and machines, in workforce and customer settings.

## Key terms

- **Identity:** The digital representation of a person or machine.
- **IAM:** Processes and technology controlling who has access to what.
- **Identity provider (IdP):** A system that authenticates users and vouches for them to applications.
- **Credential:** Something used to prove an identity, such as a password or key.
- **CIAM:** Customer identity and access management.
