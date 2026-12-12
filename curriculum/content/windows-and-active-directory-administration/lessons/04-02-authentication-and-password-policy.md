---
title: Authentication and password policy
module: 4
position: 2
minutes: 30
objectives:
  - Explain how Kerberos and NTLM authentication work
  - Configure password and lockout policy for the domain
  - Use fine-grained password policies for special accounts
  - Plan for passphrases, MFA and reducing NTLM
skills: [active-directory, security-principles]
sources:
  - title: "Microsoft Learn: Kerberos authentication overview"
    url: https://learn.microsoft.com/en-us/windows-server/security/kerberos/kerberos-authentication-overview
  - title: "Microsoft Learn: Fine-grained password policies"
    url: https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/fine-grained-password-policies
  - title: "NIST SP 800-63B: Digital Identity Guidelines, Authentication"
    url: https://pages.nist.gov/800-63-4/sp800-63b.html
---

## Why this matters

Every sign-in, file access and printer connection in a domain is an authentication. Understanding Kerberos explains many everyday problems (time skew, "access denied" after a group change, SPN errors), and the password policy you set decides how easy it is for attackers to guess their way in.

## Kerberos in brief

The domain controller runs the **Key Distribution Center (KDC)**.

```text
1. Sign-in:   client ──(proves knowledge of password)──► KDC         gets a TGT (ticket-granting ticket, ~10 hours)
2. Access:    client ──(TGT + "I want cifs/srv01")──────► KDC         gets a service ticket for SRV01
3. Use:       client ──(service ticket)─────────────────► SRV01       access, without the password crossing the network
```

Consequences:

- The ticket contains the user's **group memberships**, so new groups apply after the next sign-in (or `klist purge` and a new ticket).
- **Clocks** must be within 5 minutes.
- Services are identified by **Service Principal Names (SPNs)** like `HTTP/intranet.corp.mati-tech.info`; duplicate or missing SPNs cause authentication failures (`setspn -Q`, `setspn -X`).
- Kerberos needs **names**; connecting by IP address (`\\10.0.0.11\share`) usually falls back to NTLM.

```powershell
klist                  # show tickets for the current user
klist purge            # discard tickets (they're requested again)
```

## NTLM

NTLM is the older challenge-response protocol, still used for local accounts, IP-address access and some old applications. It's weaker (relay attacks, pass-the-hash). Plan to reduce it: audit NTLM use (Group Policy "Network security: Restrict NTLM: Audit…"), fix the sources, then restrict it. Microsoft is gradually deprecating NTLM in newer Windows versions.

## Domain password and lockout policy

The domain-wide policy for normal accounts lives in the **Default Domain Policy** GPO (Computer Configuration → Policies → Windows Settings → Security Settings → Account Policies), or with PowerShell:

```powershell
Get-ADDefaultDomainPasswordPolicy
Set-ADDefaultDomainPasswordPolicy -Identity corp.mati-tech.info `
    -MinPasswordLength 14 -ComplexityEnabled $true -PasswordHistoryCount 24 `
    -MaxPasswordAge 365.00:00:00 -MinPasswordAge 1.00:00:00 `
    -LockoutThreshold 10 -LockoutDuration 00:15:00 -LockoutObservationWindow 00:15:00
```

Modern guidance (NIST SP 800-63B, Microsoft):

- **Length beats complexity:** encourage passphrases (`maize-river-kabul-blue`), 14+ characters.
- **Don't force frequent changes** without reason; change when there's evidence of compromise. (Many organisations still use a long maximum age as a compromise, as above.)
- **Block known-bad passwords** (breached lists, company name, `Spring2026!`): Microsoft Entra Password Protection can do this for on-premises AD, or third-party filters.
- **Lockout** after a moderate number of failures (for example 10) slows guessing without letting attackers lock everyone out easily.
- **MFA** for remote access, email and admins (through Entra ID, module 5, or a VPN/RDS MFA solution).

## Fine-grained password policies

Some accounts need stricter rules (admins, service accounts). **Password Settings Objects (PSOs)** apply to groups or users:

```powershell
New-ADFineGrainedPasswordPolicy -Name "PSO-Admins" -Precedence 10 `
    -MinPasswordLength 20 -ComplexityEnabled $true -PasswordHistoryCount 24 `
    -LockoutThreshold 5 -LockoutDuration 00:30:00 -LockoutObservationWindow 00:30:00 `
    -MaxPasswordAge 180.00:00:00 -MinPasswordAge 1.00:00:00 -ReversibleEncryptionEnabled $false
Add-ADFineGrainedPasswordPolicySubject -Identity "PSO-Admins" -Subjects "GG-Tier0-Admins"
Get-ADUserResultantPasswordPolicy -Identity t0-mati
```

The lowest precedence number wins if several apply.

## Account lockouts in practice

A common ticket: "My account keeps locking." Usually an old password saved somewhere (phone mail app, mapped drive with saved credentials, a service or scheduled task, a second PC still signed in). Find the source: on the **PDC emulator**, event **4740** shows the locked account and the **caller computer**; then check that device. Microsoft's Account Lockout Status tool or a short PowerShell query helps:

```powershell
Get-WinEvent -ComputerName (Get-ADDomain).PDCEmulator -FilterHashtable @{LogName='Security'; Id=4740} -MaxEvents 20 |
    Select-Object TimeCreated, @{n='User'; e={$_.Properties[0].Value}}, @{n='From'; e={$_.Properties[1].Value}}
```

## Common mistakes

- **Short, complex passwords changed every 30 days**, which leads to `Password1!`, `Password2!`.
- **Lockout threshold of 3**, causing constant help desk calls.
- **Editing a different GPO** for the domain password policy (only one at the domain level takes effect; use PSOs for exceptions).
- **Accessing servers by IP**, forcing NTLM.

## Try it

1. A user added to a group yesterday still can't open the folder. Why might that be, and what's the quick fix?
2. Service accounts must have 30-character passwords while staff need 14. How?

Possible answers: 1. Their Kerberos ticket still has the old group list; sign out and in again (or `klist purge` for network access and reconnect). Also check replication and the permissions themselves. 2. Domain policy with 14 characters; a PSO with 30 characters linked to a group containing the service accounts (better still: convert them to gMSAs).

## Summary

- Kerberos uses tickets from the KDC; it needs names, SPNs and synchronised clocks, and tickets carry group memberships.
- NTLM is a weaker fallback; audit and reduce it.
- Set one domain password and lockout policy (length, banned passwords, moderate lockout, MFA); use PSOs for exceptions.
- Find lockout sources with event 4740 on the PDC emulator.

## Key terms

- **Kerberos / KDC:** The domain authentication protocol / the service on DCs that issues tickets.
- **TGT:** Ticket-granting ticket, proof of sign-in used to request service tickets.
- **SPN:** Service Principal Name identifying a service for Kerberos.
- **NTLM:** An older challenge-response authentication protocol.
- **PSO (fine-grained password policy):** A password policy applied to specific users or groups.
- **Account lockout:** Temporarily disabling sign-in after repeated failures.
