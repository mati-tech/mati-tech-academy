---
title: Users, groups and organisational units
module: 2
position: 3
minutes: 35
objectives:
  - Design an OU structure for administration and Group Policy
  - Create, update, disable and find user and computer accounts
  - Use security groups with the AGDLP pattern
  - Delegate tasks such as password resets to the help desk
skills: [active-directory, powershell-administration]
sources:
  - title: "Microsoft Learn: ActiveDirectory PowerShell module"
    url: https://learn.microsoft.com/en-us/powershell/module/activedirectory/
  - title: "Microsoft Learn: Active Directory security groups"
    url: https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups
  - title: "Microsoft Learn: Delegating administration by using OU objects"
    url: https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/delegating-administration-by-using-ou-objects
---

## Why this matters

Most daily Windows admin work is here: new staff, leavers, password resets, "give Sara access to the finance folder". A clean OU structure and consistent use of groups make this fast and safe; a messy one leads to people with access they shouldn't have and nobody knowing why.

## Designing OUs

OUs exist for two reasons: **applying Group Policy** and **delegating administration**. Design for those, not to mirror the organisation chart exactly.

```text
corp.mati-tech.info
├── Admin                      (tier-0 accounts and groups, tightly controlled)
├── Corp
│   ├── Users
│   │   ├── Kabul
│   │   └── Herat
│   ├── Computers
│   │   ├── Laptops
│   │   └── Desktops
│   ├── Servers
│   ├── Groups
│   └── Service Accounts
└── Disabled                   (leavers, before deletion)
```

Don't use the built-in `Users` and `Computers` containers for real objects: they're containers, not OUs, so you can't link Group Policy to them.

```powershell
New-ADOrganizationalUnit -Name "Corp" -Path "DC=corp,DC=mati-tech,DC=info"
New-ADOrganizationalUnit -Name "Users" -Path "OU=Corp,DC=corp,DC=mati-tech,DC=info"
```

OUs are protected from accidental deletion by default; keep it that way.

## User accounts

```powershell
$password = Read-Host -AsSecureString "Initial password"
New-ADUser -Name "Sara Ahmadi" -GivenName "Sara" -Surname "Ahmadi" `
    -SamAccountName "sara.ahmadi" -UserPrincipalName "sara.ahmadi@mati-tech.info" `
    -Path "OU=Kabul,OU=Users,OU=Corp,DC=corp,DC=mati-tech,DC=info" `
    -Department "Teaching" -Title "Mathematics teacher" `
    -AccountPassword $password -ChangePasswordAtLogon $true -Enabled $true

Get-ADUser sara.ahmadi -Properties Department, LastLogonDate, Enabled
Set-ADUser sara.ahmadi -Title "Head of mathematics" -Manager "rahim.karimi"
Set-ADAccountPassword sara.ahmadi -Reset -NewPassword (Read-Host -AsSecureString "New password")
Unlock-ADAccount sara.ahmadi
Disable-ADAccount sara.ahmadi
```

- **sAMAccountName** (`sara.ahmadi`, used as `CORP\sara.ahmadi`) and **UPN** (`sara.ahmadi@mati-tech.info`, like an email address; best for sign-in and cloud sync).
- Use a naming standard and fill in attributes (department, title, manager): other systems and address books use them.

Finding accounts with `-Filter` (fast, filtered on the DC):

```powershell
Get-ADUser -Filter "Department -eq 'Teaching'" -SearchBase "OU=Users,OU=Corp,DC=corp,DC=mati-tech,DC=info"

# enabled users who haven't signed in for 90 days
$cutoff = (Get-Date).AddDays(-90)
Get-ADUser -Filter "Enabled -eq 'True' -and LastLogonTimestamp -lt $($cutoff.ToFileTime())" -Properties LastLogonDate |
    Select-Object Name, LastLogonDate
Search-ADAccount -AccountInactive -TimeSpan 90.00:00:00 -UsersOnly
Search-ADAccount -LockedOut
```

(`LastLogonTimestamp` replicates with a delay of up to about 14 days, which is fine for finding stale accounts.)

**Leavers:** disable the account immediately, remove group memberships (keep a record), move it to `Disabled`, and delete it after your retention period. Don't delete on day one: you may need the mailbox, files or audit trail.

## Groups

- **Security groups** grant permissions; **distribution groups** are only for email lists.
- **Scopes:**
  - **Global:** members from the same domain; used to group *people* by role (`GG-Teachers-Kabul`).
  - **Domain local:** used to grant *permissions* on resources in its domain (`DL-FinanceShare-Modify`).
  - **Universal:** members from any domain in the forest; useful in multi-domain forests.

The classic pattern **AGDLP**: **A**ccounts go into **G**lobal groups, global groups into **D**omain **L**ocal groups, and **P**ermissions are granted to the domain local groups.

```text
sara.ahmadi ─► GG-Finance-Staff ─► DL-FinanceShare-Modify ─► Modify permission on \\SRV01\Finance
```

Adding a new finance employee is then one group membership; auditing "who can change the finance share" is reading two groups.

```powershell
New-ADGroup -Name "GG-Finance-Staff" -GroupScope Global -GroupCategory Security -Path "OU=Groups,OU=Corp,DC=corp,DC=mati-tech,DC=info"
New-ADGroup -Name "DL-FinanceShare-Modify" -GroupScope DomainLocal -GroupCategory Security -Path "OU=Groups,OU=Corp,DC=corp,DC=mati-tech,DC=info"
Add-ADGroupMember -Identity "DL-FinanceShare-Modify" -Members "GG-Finance-Staff"
Add-ADGroupMember -Identity "GG-Finance-Staff" -Members "sara.ahmadi"
Get-ADGroupMember "DL-FinanceShare-Modify" -Recursive | Select-Object Name
Get-ADPrincipalGroupMembership sara.ahmadi | Select-Object Name
```

Group membership changes take effect at the user's **next sign-in** (the Kerberos ticket contains the groups).

Never grant permissions to individual users, and keep membership of powerful built-in groups (Domain Admins, Enterprise Admins, Administrators, Account Operators, Backup Operators) to the absolute minimum.

## Computer accounts

```powershell
Get-ADComputer -Filter * -SearchBase "OU=Laptops,OU=Computers,OU=Corp,DC=corp,DC=mati-tech,DC=info" -Properties OperatingSystem, LastLogonDate
Move-ADObject -Identity "CN=CL01,CN=Computers,DC=corp,DC=mati-tech,DC=info" -TargetPath "OU=Laptops,OU=Computers,OU=Corp,DC=corp,DC=mati-tech,DC=info"
```

If a computer's secure channel with the domain breaks ("The trust relationship between this workstation and the primary domain failed"), repair it with `Test-ComputerSecureChannel -Repair -Credential CORP\helpdesk-admin` instead of rejoining.

## Delegation

Give the help desk exactly what it needs, for example resetting passwords and unlocking accounts in `OU=Users`, without making them Domain Admins: in Active Directory Users and Computers, right-click the OU → **Delegate Control** → choose the group (`GG-Helpdesk`) → "Reset user passwords and force password change at next logon". Document every delegation.

## Common mistakes

- **Everyone in Domain Admins** "to make things work".
- **Permissions granted to individual users** instead of groups.
- **Deleting leavers immediately** or never disabling them.
- **Real objects left in the default containers**, out of reach of Group Policy.

## Try it

1. A new teacher, Ahmad Noori, joins in Herat and needs the shared teaching materials (Modify). List the steps using AGDLP.
2. Write a command that lists all disabled user accounts.

Possible answers: 1. Create the user in `OU=Herat,OU=Users,OU=Corp` with the naming standard and attributes; add him to `GG-Teachers-Herat` (a global group already nested in `DL-TeachingMaterials-Modify`, which has Modify on the share); he signs in and gets access. No permission changes on the folder are needed. 2. `Get-ADUser -Filter "Enabled -eq 'False'" | Select-Object Name, SamAccountName` (or `Search-ADAccount -AccountDisabled -UsersOnly`).

## Summary

- Design OUs for Group Policy and delegation; don't use the default containers for real objects.
- Manage users with the ActiveDirectory module; use `-Filter` and `-SearchBase` to find objects fast; disable leavers first.
- Use AGDLP: people in global groups, global groups in domain local groups, permissions on domain local groups.
- Delegate specific tasks on OUs instead of handing out admin rights.

## Key terms

- **OU:** An organisational unit, a container for objects that can have Group Policy and delegated permissions.
- **UPN / sAMAccountName:** `user@domain`-style sign-in name / the older `DOMAIN\user` name.
- **Global / domain local / universal group:** Group scopes for grouping people, granting permissions, and spanning domains.
- **AGDLP:** Accounts → Global groups → Domain Local groups → Permissions.
- **Delegation:** Granting specific administrative rights on part of the directory.
- **Secure channel:** The trust relationship between a domain computer and the domain.
