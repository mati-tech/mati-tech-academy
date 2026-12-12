---
title: Group Policy
module: 3
position: 1
minutes: 35
objectives:
  - Explain how Group Policy Objects are processed (LSDOU, inheritance, precedence)
  - Create and link GPOs for computer and user settings
  - Filter policies with security groups and WMI, and use preferences
  - Troubleshoot with gpupdate, gpresult and the Resultant Set of Policy
skills: [group-policy]
sources:
  - title: "Microsoft Learn: Group Policy overview"
    url: https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-policy/group-policy-overview
  - title: "Microsoft Learn: GroupPolicy PowerShell module"
    url: https://learn.microsoft.com/en-us/powershell/module/grouppolicy/
  - title: "Microsoft Learn: gpresult"
    url: https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/gpresult
---

## Why this matters

Group Policy lets you configure every computer and user in the domain from one place: lock screens after 10 minutes, map the shared drive, block USB storage, deploy printers, set the browser home page, enforce security baselines. It's how a small IT team manages hundreds of PCs consistently.

## Group Policy Objects

A **GPO** is a collection of settings with two halves:

- **Computer Configuration:** applies to computers, at start-up and every ~90 minutes (with a random offset).
- **User Configuration:** applies to users at sign-in and in the background.

Each half has **Policies** (enforced, the user can't change them; mostly registry settings defined by ADMX templates, plus security settings and scripts) and **Preferences** (drive maps, printers, shortcuts, files, registry items; applied but users may change them; very flexible with item-level targeting).

GPOs are managed with the **Group Policy Management Console** (`gpmc.msc`) or the `GroupPolicy` PowerShell module.

## Where policies apply: LSDOU

GPOs are **linked** to sites, domains or OUs, and applied in this order:

1. **L**ocal policy on the computer
2. **S**ite
3. **D**omain
4. **O**Us, from parent to child

Later wins when settings conflict, so the OU closest to the object has the final word. Two exceptions:

- **Enforced** on a link: that GPO wins over lower ones and can't be blocked. Use rarely (for critical security settings).
- **Block inheritance** on an OU: ignores GPOs from above (except enforced ones). Avoid; it makes behaviour hard to predict.

A GPO linked to an OU applies to the **users and computers in that OU** (and its children), not to groups.

## Create and link

```powershell
New-GPO -Name "WS - Screen lock 10 min" |
    New-GPLink -Target "OU=Computers,OU=Corp,DC=corp,DC=mati-tech,DC=info"

Set-GPRegistryValue -Name "WS - Screen lock 10 min" `
    -Key "HKLM\Software\Microsoft\Windows\CurrentVersion\Policies\System" `
    -ValueName "InactivityTimeoutSecs" -Type DWord -Value 600
```

Most people edit settings in the editor (right-click the GPO → Edit). Examples of where things are:

| Setting | Path in the editor |
| --- | --- |
| Lock after inactivity | Computer Configuration → Policies → Windows Settings → Security Settings → Local Policies → Security Options → "Interactive logon: Machine inactivity limit" |
| Block removable storage | Computer Configuration → Policies → Administrative Templates → System → Removable Storage Access |
| Map a drive | User Configuration → Preferences → Windows Settings → Drive Maps |
| Firewall rules | Computer Configuration → Policies → Windows Settings → Security Settings → Windows Defender Firewall with Advanced Security |
| Password policy for the domain | Default Domain Policy (lesson 4.2) |

**Good practice:** one purpose per GPO, a naming convention (`WS -` for workstations, `SRV -`, `U -` for user settings), a description, and don't edit the **Default Domain Policy** or **Default Domain Controllers Policy** except for the settings that belong there. Disable the unused half of a GPO (for example "User configuration settings disabled") to speed processing.

## Filtering

- **Security filtering:** by default a GPO applies to **Authenticated Users**. Replace that with a group (`GG-Finance-Staff`) to target only its members. The computer account (or Domain Computers) still needs **Read** permission, or user policies may fail.
- **WMI filters:** apply only if a query matches, for example only laptops or only Windows 11: `SELECT * FROM Win32_OperatingSystem WHERE Version LIKE "10.0.2%" AND ProductType = 1`.
- **Item-level targeting** in Preferences: map the drive only for members of a group, or only on a certain subnet.

## Applying and troubleshooting

```powershell
gpupdate /force                         # on the client: apply now
gpresult /r                             # summary: applied and filtered GPOs for user and computer
gpresult /h C:\Temp\gp.html             # detailed HTML report (run as the user and as admin)
Get-GPResultantSetOfPolicy -Computer CL01 -User "CORP\sara.ahmadi" -ReportType Html -Path C:\Temp\rsop.html
Invoke-GPUpdate -Computer CL01 -Force   # remotely
```

When a setting doesn't apply, check in order:

1. Is the **object in the OU** where the GPO is linked? (Computer settings follow the computer's OU; user settings the user's OU.)
2. Is the GPO in `gpresult` under **applied** or **denied**, and why (security filtering, WMI filter, empty, disabled)?
3. Is it the right **half** (computer vs user)?
4. Is another GPO with higher precedence overriding it?
5. Has the client **received** it (`gpupdate /force`; some settings need a restart or sign-out)? Check the event log: Applications and Services Logs → Microsoft → Windows → GroupPolicy → Operational.
6. Is replication of SYSVOL and AD healthy between DCs?

**Group Policy Modeling** in GPMC simulates what would apply before you make a change.

## Backups

```powershell
Backup-GPO -All -Path "\\SRV01\Backups\GPO"
Restore-GPO -Name "WS - Screen lock 10 min" -Path "\\SRV01\Backups\GPO"
```

Back up before edits, and test new GPOs on a pilot OU first.

## Common mistakes

- **Linking a GPO to an OU containing only groups** and expecting it to apply to members.
- **Putting computer settings in a GPO linked to the users OU** (or the reverse).
- **Removing Authenticated Users without granting computers Read.**
- **Giant GPOs with dozens of unrelated settings**, and editing the default policies freely.

## Try it

1. You link a GPO that maps `S:` to `\\SRV01\Shared` (User Configuration → Preferences) to `OU=Computers`. Users don't get the drive. Why, and how do you fix it?
2. Finance users must not use USB storage, but everyone else may. How do you set this up?

Possible answers: 1. User settings apply based on the user's OU, and no user objects are in the computers OU. Link the GPO to the users OU instead (or use loopback processing if the requirement is per computer). 2. Create a GPO with the removable storage deny settings in **User Configuration** → Administrative Templates → System → Removable Storage Access, link it to the users OU, and replace Authenticated Users in security filtering with `GG-Finance-Staff` (keeping Read for Authenticated Users or Domain Computers via Delegation).

## Summary

- GPOs hold computer and user settings, as enforced Policies or flexible Preferences.
- Processing order is Local, Site, Domain, OU (parent to child); later wins, Enforced overrides.
- Target with links, security filtering, WMI filters and item-level targeting.
- Troubleshoot with `gpresult`, RSoP, the GroupPolicy event log, and back up GPOs before changes.

## Key terms

- **GPO:** A Group Policy Object containing settings.
- **Link:** The connection of a GPO to a site, domain or OU.
- **LSDOU:** Local, Site, Domain, OU processing order.
- **Security filtering:** Limiting which users or computers a GPO applies to.
- **Preferences:** Group Policy items users can change, with item-level targeting.
- **RSoP:** Resultant Set of Policy, the final combined settings for a user and computer.
