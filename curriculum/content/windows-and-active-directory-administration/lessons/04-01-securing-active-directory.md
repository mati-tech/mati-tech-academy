---
title: Securing Active Directory
module: 4
position: 1
minutes: 35
objectives:
  - Explain why attackers target Active Directory and common attack paths
  - Separate privileged accounts with an administrative tier model
  - Use Protected Users, gMSAs and Windows LAPS
  - Audit AD security and monitor privileged groups
skills: [active-directory, security-principles]
sources:
  - title: "Microsoft Learn: Best practices for securing Active Directory"
    url: https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/best-practices-for-securing-active-directory
  - title: "Microsoft Learn: Windows LAPS overview"
    url: https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-overview
  - title: "Microsoft Learn: Enterprise access model"
    url: https://learn.microsoft.com/en-us/security/privileged-access-workstations/privileged-access-access-model
  - title: "CISA: Detecting and Mitigating Active Directory Compromises"
    url: https://www.cisa.gov/resources-tools/resources/detecting-and-mitigating-active-directory-compromises
---

## Why this matters

In almost every serious ransomware attack on a Windows organisation, the attackers' goal is **Domain Admin**: with it they can push ransomware to every computer at once through Group Policy. Attack paths are usually simple: an admin signed in on an infected PC, the same local admin password on every machine, an old service account with a weak password. Most can be closed with the measures in this lesson.

## How attackers move

1. **Initial access:** phishing or an exposed service gives control of one workstation.
2. **Credential theft:** tools read passwords or hashes from memory of accounts that signed in on that machine.
3. **Lateral movement:** the same local admin password works on other PCs; a help desk or admin account was cached on one of them.
4. **Privilege escalation:** a domain admin's credentials are found, or a weak service account is cracked (**Kerberoasting**: requesting service tickets and cracking them offline).
5. **Domain dominance:** ransomware, data theft, persistence.

## The tier model

Separate accounts and machines by what they control:

| Tier | Controls | Accounts | Signs in on |
| --- | --- | --- | --- |
| **Tier 0** | AD itself: DCs, AD admins, PKI, Entra Connect, backup of DCs | `t0-mati` (Domain Admins) | DCs and tier-0 admin workstations only |
| **Tier 1** | Servers and applications | `t1-mati` (server admin groups) | Servers and admin workstations |
| **Tier 2** | Workstations and users | `t2-mati` (help desk, workstation admins) | Workstations |

Rule: a higher-tier account **never signs in** to a lower-tier machine, because its credentials could be stolen there. Everyday work (email, web) uses a normal account with **no admin rights**. Enforce it with Group Policy "Deny log on locally / through Remote Desktop" for tier-0 groups on tier-1 and tier-2 machines, and use **Privileged Access Workstations (PAWs)** for tier 0.

Keep **Domain Admins** and **Enterprise Admins** almost empty (2–3 named people); use delegation (lesson 2.3) for everything else. Keep a **break-glass** account with a long password stored offline.

## Built-in protections

- **Protected Users** group: members can't use NTLM, weak Kerberos encryption or cached credentials, and their tickets are short-lived. Put admin accounts in it (test first; it can break old applications).
- **"Account is sensitive and cannot be delegated"** on admin accounts.
- **Group Managed Service Accounts (gMSAs):** for services and scheduled tasks; AD generates and rotates a 240-character password automatically, so nobody knows it and Kerberoasting doesn't work.

```powershell
Add-KdsRootKey -EffectiveImmediately          # once per forest (in production, wait for replication)
New-ADServiceAccount -Name "gmsa-webapp" -DNSHostName "gmsa-webapp.corp.mati-tech.info" `
    -PrincipalsAllowedToRetrieveManagedPassword "GG-WebServers"
# on the server: Install-ADServiceAccount gmsa-webapp; then run the service as CORP\gmsa-webapp$
```

## Windows LAPS

If every PC has the same local Administrator password, one stolen PC compromises them all. **Windows LAPS** (built into Windows 11, Windows Server 2019+ with updates) sets a unique random local admin password per computer, rotates it, and stores it in AD (encrypted) or Entra ID.

```powershell
Update-LapsADSchema                                       # once per forest
Set-LapsADComputerSelfPermission -Identity "OU=Computers,OU=Corp,DC=corp,DC=mati-tech,DC=info"
# configure with Group Policy: Computer Configuration > Administrative Templates > System > LAPS
#   "Configure password backup directory" = Active Directory, password length, age, encryption
Get-LapsADPassword -Identity CL01 -AsPlainText           # authorised help desk retrieves it
```

Only a small group (for example `GG-Helpdesk-LAPS`) may read the passwords; reading is audited.

## Other important settings

- Disable **SMBv1**, **LLMNR** and **NetBIOS over TCP/IP** where possible (they enable credential capture).
- Require **SMB signing** and **LDAP signing/channel binding**.
- Remove **unconstrained delegation** from servers.
- Use long passphrases (25+ characters) for any remaining service accounts with SPNs, or convert them to gMSAs.
- Keep DCs dedicated: no other roles, no browsing, no third-party software beyond what's needed.

## Auditing and monitoring

- Run assessment tools regularly: **PingCastle** (free for internal use) or **Purple Knight** give a score and a prioritised list; Microsoft Defender for Identity monitors attacks if you have the licence.
- Alert on changes to privileged groups (event IDs **4728/4732/4756** member added to a group) and on new admin sign-ins.

```powershell
Get-ADGroupMember "Domain Admins" -Recursive | Select-Object Name, SamAccountName
Get-ADUser -Filter "ServicePrincipalName -like '*'" -Properties ServicePrincipalName, PasswordLastSet |
    Select-Object Name, PasswordLastSet                    # Kerberoastable accounts to review
Get-ADComputer -Filter "TrustedForDelegation -eq 'True'"   # unconstrained delegation (DCs are expected)
```

## Common mistakes

- **Daily work with a Domain Admin account.**
- **Same local admin password everywhere**, no LAPS.
- **Service accounts in Domain Admins** with passwords that never change.
- **No monitoring** of privileged group changes.

## Try it

1. A help desk technician signs in to users' PCs with an account that is a Domain Admin. What's the risk and what should change?
2. Name three quick wins for a small school's AD that has never been hardened.

Possible answers: 1. If any of those PCs is compromised, the Domain Admin credentials can be stolen and the whole domain taken over. Give the help desk a tier-2 account with only delegated rights and local admin via LAPS; keep Domain Admin separate, used only on DCs or a PAW. 2. Deploy Windows LAPS; reduce Domain Admins to two named accounts not used for daily work; run PingCastle and fix the top findings (for example disable SMBv1, review service accounts and old admin accounts); alert on privileged group changes.

## Summary

- Attackers aim for Domain Admin via stolen credentials and reused passwords.
- Separate tiers: admin accounts never sign in to lower-tier machines; everyday accounts have no admin rights.
- Use Protected Users, gMSAs, Windows LAPS, and remove weak protocols and unconstrained delegation.
- Assess with PingCastle or similar and monitor privileged groups.

## Key terms

- **Tier model:** Separating administrative accounts and systems by level of control.
- **Privileged Access Workstation:** A hardened computer used only for administration.
- **Kerberoasting:** Cracking passwords of service accounts from Kerberos service tickets.
- **gMSA:** A managed service account with an automatically rotated password.
- **Windows LAPS:** Unique, rotated local administrator passwords stored in AD or Entra ID.
- **Protected Users:** A group that applies stronger credential protections to its members.
