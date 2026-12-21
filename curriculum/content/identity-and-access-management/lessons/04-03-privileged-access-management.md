---
title: Privileged access management
module: 4
position: 3
minutes: 30
objectives:
  - Identify privileged accounts
  - Use vaulting, session recording and tiering
  - Plan break-glass accounts
skills: [identity-security-operations]
sources:
  - title: "Microsoft: Enterprise access model (privileged access)"
    url: https://learn.microsoft.com/en-us/security/privileged-access-workstations/privileged-access-access-model
  - title: "CIS Controls v8: Control 5 and 6 (account and access management)"
    url: https://www.cisecurity.org/controls/v8
  - title: "Microsoft: Manage emergency access accounts in Entra ID"
    url: https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/security-emergency-access
---

## Why this matters

Ransomware groups don't stop at one laptop: they hunt for **admin credentials**, because domain or cloud admin rights let them disable backups and encrypt everything at once. **Privileged access management (PAM)** is the set of controls that makes those credentials rare, hard to steal and closely watched.

## What counts as privileged

- **Directory admins**: Domain Admins, Enterprise Admins, Entra ID Global Administrators.
- **Cloud admins**: AWS root and administrator roles, Azure Owner, GCP Organisation Admin.
- **Infrastructure**: root on servers, hypervisor and backup console admins, network device admins.
- **Application admins**: ERP superusers, database `sa`/`postgres`, CI/CD admins who can deploy anything.
- **Service accounts** with broad rights, and **break-glass** emergency accounts.
- **Business-privileged** users: people who approve large payments or see all salaries.

Start PAM by **discovering** them all; there are always more than expected.

## Core PAM controls

| Control | What it does |
|---|---|
| **Vaulting** | Admin passwords and keys stored in a vault (CyberArk, HashiCorp Vault, Delinea, Bitwarden for small teams); users check them out, and passwords **rotate** after use |
| **Just-in-time elevation** | No standing admin; elevation on request with approval and expiry |
| **Strong MFA** | Phishing-resistant MFA required for every privileged action |
| **Session management** | Admin sessions go through a proxy or bastion, are **recorded** and can be terminated |
| **Privileged access workstations** | Dedicated, hardened devices for admin work; no email or web browsing |
| **Monitoring** | Alerts on new admins, out-of-hours elevation and unusual commands |

## Tiering

The **tier model** separates assets by how much control they give, and forbids higher-tier credentials from being used on lower-tier machines:

- **Tier 0 / control plane**: domain controllers, identity providers, PKI, cloud tenant admins.
- **Tier 1 / management and data plane**: servers, applications, databases.
- **Tier 2 / user access**: workstations and user devices.

If a Domain Admin logs into an ordinary laptop to fix a printer, their credentials are left in memory on a Tier 2 machine, where malware can steal them. Tiering rules forbid that: help-desk staff use separate, limited Tier 2 admin accounts.

## Break-glass accounts

When SSO, MFA or the identity provider fails, you still need a way in. **Break-glass** (emergency access) accounts:

- At least **two**, cloud-only (not dependent on on-premises sync or federation).
- Very long random passwords or FIDO2 keys stored physically in a safe, split between people.
- **Excluded** from policies that could lock them out, but **alerted on every sign-in**.
- **Tested** regularly (for example quarterly) and reviewed.

## Common mistakes

- **Daily work with admin accounts.**
- **Shared admin passwords** in spreadsheets or chat.
- **Admin credentials used on workstations**, breaking tiering.
- **Service accounts in Domain Admins** "because it was easier".
- **Break-glass accounts nobody tested**, or whose sign-ins nobody monitors.

## Try it

A company of 200 people has 14 members of Domain Admins, including two service accounts and the CEO. Propose the first five PAM actions.

Possible answer: (1) remove the CEO and anyone who doesn't administer AD, giving others delegated rights in specific OUs; (2) move the service accounts out of Domain Admins to least-privilege rights, with managed passwords (gMSA); (3) give remaining admins separate admin accounts with phishing-resistant MFA, ideally with just-in-time elevation; (4) block Tier 0 accounts from logging on to workstations and servers; (5) alert on any change to privileged group membership and create two monitored break-glass accounts.

## Summary

- Privileged accounts are the main target in serious attacks; discover them all first.
- Vault and rotate credentials, use just-in-time elevation, strong MFA, recorded sessions and dedicated admin workstations.
- Apply tiering so high-privilege credentials never touch lower tiers, and keep tested, monitored break-glass accounts.

## Key terms

- **PAM:** Controls for managing and monitoring privileged access.
- **Credential vault:** A secure store that issues and rotates privileged credentials.
- **Tier model:** Separating assets and admin accounts by control level.
- **Privileged access workstation (PAW):** A hardened device used only for admin tasks.
- **Break-glass account:** An emergency account for when normal access fails.
- **Session recording:** Capturing privileged sessions for audit.
