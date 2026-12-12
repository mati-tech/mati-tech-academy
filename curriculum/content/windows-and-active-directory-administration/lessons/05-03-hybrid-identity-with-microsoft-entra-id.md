---
title: Hybrid identity with Microsoft Entra ID
module: 5
position: 3
minutes: 30
objectives:
  - Explain the difference between Active Directory and Microsoft Entra ID
  - Synchronise users with Entra Connect Sync or Cloud Sync
  - Choose a sign-in method and configure hybrid join
  - Protect cloud sign-in with MFA and Conditional Access
skills: [active-directory]
sources:
  - title: "Microsoft Learn: What is hybrid identity with Microsoft Entra ID?"
    url: https://learn.microsoft.com/en-us/entra/identity/hybrid/whatis-hybrid-identity
  - title: "Microsoft Learn: Choose the right authentication method"
    url: https://learn.microsoft.com/en-us/entra/identity/hybrid/connect/choose-ad-authn
  - title: "Microsoft Learn: What is Conditional Access?"
    url: https://learn.microsoft.com/en-us/entra/identity/conditional-access/overview
---

## Why this matters

Most organisations with Active Directory also use Microsoft 365 (email, Teams, OneDrive) or other cloud apps. Staff should use one identity for both, with the same password and policies, and leavers should lose access everywhere at once. That's **hybrid identity**: on-premises AD connected to **Microsoft Entra ID** (formerly Azure Active Directory).

## AD vs Entra ID

| | Active Directory Domain Services | Microsoft Entra ID |
| --- | --- | --- |
| Where | Your domain controllers | Microsoft's cloud |
| Protocols | Kerberos, NTLM, LDAP, Group Policy | OAuth 2.0, OpenID Connect, SAML, SCIM |
| Manages | Domain-joined PCs, servers, file shares, on-prem apps | Microsoft 365, SaaS apps, cloud devices |
| Structure | Forests, domains, OUs, GPOs | Flat tenant, groups, administrative units; Intune for devices |

Entra ID is **not** "AD in the cloud": it has no OUs or Group Policy. Organisations often keep AD for local resources and use Entra ID for the cloud; new organisations increasingly go cloud-only.

## Synchronisation

Two Microsoft tools copy users, groups and (optionally) password hashes from AD to Entra ID:

- **Microsoft Entra Connect Sync:** installed on a Windows server; full features (device writeback, complex topologies).
- **Microsoft Entra Cloud Sync:** a lightweight agent configured from the cloud; recommended for new and simple deployments and for multi-forest scenarios.

Preparation:

1. Clean up AD: remove stale accounts, fix duplicates, and set each user's **UPN** to a domain you own and verify in Entra ID (`sara.ahmadi@mati-tech.info`, not `@corp.local`).
2. Choose which OUs to sync (not service accounts or admin accounts).
3. Install the sync server/agent and treat it as **tier 0**: it can change identities.

AD remains the **source of authority**: you change synced users in AD, and the change flows to the cloud (sync runs every 30 minutes by default; Cloud Sync about every 2 minutes).

## Sign-in methods

| Method | How | Notes |
| --- | --- | --- |
| **Password hash synchronisation (PHS)** | A hash of the password hash is synced; Entra ID checks passwords | Recommended default: simple, resilient, enables leaked-credential detection |
| **Pass-through authentication (PTA)** | Entra ID asks on-prem agents to check the password with AD | Passwords stay on-prem; depends on agents being up |
| **Federation (AD FS)** | Sign-in redirected to your own servers | Complex; only for special requirements; Microsoft recommends moving away |

Add **Seamless SSO** (or Windows Hello for Business / Entra joined devices) so users on domain PCs don't type passwords again. **Self-service password reset** with **password writeback** lets users reset in the cloud and update AD.

## Devices

- **Microsoft Entra hybrid joined:** domain-joined PCs also registered in Entra ID; Group Policy still works; Conditional Access can require a "compliant or hybrid joined device".
- **Microsoft Entra joined:** cloud-only join, managed by **Intune**; the modern path for new laptops, especially for remote staff.

## Securing cloud sign-in

- **MFA** for everyone, with phishing-resistant methods (Microsoft Authenticator number matching, passkeys, FIDO2 keys, Windows Hello for Business) especially for admins.
- **Conditional Access** policies (Entra ID P1): require MFA, block legacy authentication, require compliant devices for sensitive apps, block sign-ins from countries where you have no staff. Start with report-only mode.
- **Security defaults** for small organisations without P1 licences: free baseline MFA and legacy-auth blocking.
- Separate **cloud-only admin accounts** (not synced from AD), so an AD compromise doesn't give cloud admin, and vice versa.
- **Privileged Identity Management** (P2) for just-in-time admin roles.

## Common mistakes

- **Syncing with `.local` UPNs**, so users sign in to the cloud with strange names.
- **Synced on-prem admin accounts as Global Administrators.**
- **Sync server treated as a normal member server.**
- **MFA "later"** after enabling cloud services.

## Try it

1. A school uses AD for 400 staff and is moving email to Microsoft 365. Outline the identity steps.
2. Why should Global Administrators in Entra ID be cloud-only accounts?

Possible answers: 1. Clean up AD and set UPNs to the verified school domain; choose the OUs to sync; deploy Entra Cloud Sync (or Connect Sync) with password hash sync and Seamless SSO; enable MFA (security defaults or Conditional Access) and self-service password reset with writeback; plan hybrid join or Entra join for devices; document leaver processes so disabling in AD removes cloud access. 2. If on-premises AD is compromised, attackers could take over synced accounts (for example by resetting passwords); cloud-only admin accounts with phishing-resistant MFA keep the cloud tenant separate from that risk.

## Summary

- Entra ID is a cloud identity service with different protocols and no OUs or GPOs; hybrid identity connects it to AD.
- Entra Connect Sync or Cloud Sync copies identities; AD remains the source; treat the sync server as tier 0.
- Password hash sync with Seamless SSO is the recommended sign-in method; hybrid or Entra join connects devices.
- Protect the cloud with MFA, Conditional Access and cloud-only admin accounts.

## Key terms

- **Microsoft Entra ID:** Microsoft's cloud identity and access service.
- **Hybrid identity:** One identity across on-premises AD and the cloud.
- **Password hash synchronisation:** Syncing a derived hash so Entra ID can verify passwords.
- **Conditional Access:** Policies that decide how and whether users can sign in based on conditions.
- **Hybrid join / Entra join:** Device registration in both AD and Entra ID / in Entra ID only.
- **Source of authority:** Where an object is created and changed.
