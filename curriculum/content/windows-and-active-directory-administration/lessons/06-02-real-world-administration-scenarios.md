---
title: Real-world administration scenarios
module: 6
position: 2
minutes: 30
objectives:
  - Run onboarding and offboarding as repeatable processes
  - Resolve common tickets quickly and safely
  - Make changes through a simple change process with rollback plans
  - Document an environment so others can run it
skills: [active-directory, windows-server-administration, group-policy]
sources:
  - title: "Microsoft Learn: Revoke-MgUserSignInSession"
    url: https://learn.microsoft.com/en-us/powershell/module/microsoft.graph.users.actions/revoke-mgusersigninsession
  - title: "ITIL 4: Change enablement (AXELOS overview)"
    url: https://www.axelos.com/certifications/itil-service-management
---

## Why this matters

Day-to-day administration is a stream of requests and small problems. Doing them well means doing them consistently, securely and with a record, so that the next person (or you in six months) understands what happened. This lesson collects the situations you'll meet most, using what you learned in this course.

## Joiners, movers, leavers

**Joiner** (new staff):

1. Request from HR or the manager with start date, department, role, site, manager (never from the person themselves).
2. Account from the template or script (lesson 6.1): correct OU, attributes, role groups.
3. Licences and mailbox (if hybrid, via synced groups), device prepared and joined, MFA registration on day one.
4. Initial password or Temporary Access Pass handed over securely.

**Mover** (role change): **remove** old groups as well as adding new ones, or people accumulate access over years ("privilege creep").

**Leaver**:

1. On the last day (or immediately for a dismissal): disable the account, reset the password, revoke cloud sessions (`Revoke-MgUserSignInSession` in Microsoft Graph PowerShell, or the Entra admin centre).
2. Record and remove group memberships; convert the mailbox or set forwarding as agreed; hand files to the manager.
3. Collect devices; remove from MFA and mobile management.
4. Move to the Disabled OU; delete after the retention period.

## Common tickets

| Ticket | Steps |
| --- | --- |
| "I forgot my password" | Verify identity by your procedure (callback to a known number, manager confirmation); reset with change-at-next-logon; prefer self-service password reset |
| "My account is locked" | `Unlock-ADAccount`; find the source with event 4740 if it repeats |
| "I can't access the folder" | Check effective access; add to the right **group**, not a permission; user signs out and in |
| "New starter's PC can't join the domain" | DNS on the PC points to the DCs; time; account permissions to join; existing computer object with the same name |
| "Trust relationship failed" | `Test-ComputerSecureChannel -Repair` with domain credentials |
| "Mapped drive missing" | `gpresult /r` (GPO applied? item-level targeting?); is the user in the targeting group? |
| "Printer not working for one floor" | Print server queue, driver, Group Policy deployment, network path; restart spooler only after checking the queue |
| "Server disk full" | Find large folders (`Get-ChildItem` + `Measure-Object`, or WinDirStat), clean logs/old updates (`Dism /Online /Cleanup-Image /StartComponentCleanup`), extend the disk, and set a monitoring alert |

Two rules: **verify identity** before any password or access change (social engineering targets the help desk), and **never** "temporarily" add someone to Domain Admins to fix a problem.

## Changing things safely

A lightweight change process stops most self-inflicted outages:

1. **Describe** the change, why, the risk, and who's affected.
2. **Plan**: steps, test (lab or pilot OU), a **rollback plan**, and the time window.
3. **Approve** (peer or change board for risky changes).
4. **Do** it as planned; record what you did (`Start-Transcript`).
5. **Verify** and close, or roll back.

Standard, low-risk changes (adding a user to a group) are pre-approved; risky ones (schema changes, new GPOs on all computers, DC upgrades, functional level raises) need the full process.

## Documentation that helps

Keep it short and current, in a wiki or Git repository:

- **Overview:** domain names, DCs and their roles (FSMO, DNS, DHCP, GC), sites and subnets, trusts, Entra sync.
- **OU and group design**, naming conventions, delegation.
- **GPO list** with purpose and owner.
- **Runbooks:** onboarding, offboarding, patching, restoring a deleted object, rebuilding a DC, DR contacts.
- **Inventory** of servers, roles, owners, support contracts.
- **Change log** and incident notes.

Generate parts automatically, for example a weekly report of DCs, FSMO holders, privileged group members and GPOs:

```powershell
$report = [ordered]@{
    Date            = Get-Date -Format 'yyyy-MM-dd'
    DomainControllers = (Get-ADDomainController -Filter * | Select-Object -ExpandProperty HostName) -join ', '
    PDCEmulator     = (Get-ADDomain).PDCEmulator
    DomainAdmins    = (Get-ADGroupMember 'Domain Admins' -Recursive | Select-Object -ExpandProperty SamAccountName) -join ', '
    GPOs            = (Get-GPO -All).Count
    StaleUsers90d   = (Search-ADAccount -AccountInactive -TimeSpan 90.00:00:00 -UsersOnly | Where-Object Enabled).Count
}
[pscustomobject]$report | Format-List
```

## Common mistakes

- **Password resets over the phone without verification.**
- **Movers keeping old access.**
- **Changes on Friday evening without a rollback plan.**
- **Documentation that only exists in one person's head.**

## Try it

1. A caller says they're the finance manager travelling abroad and urgently need their password reset and MFA removed. What do you do?
2. Write a short change plan for raising the domain functional level.

Possible answers: 1. Follow the verification procedure: call back on the number in the directory or HR records, or confirm through their manager; don't remove MFA on request (re-register through a verified process, such as a Temporary Access Pass issued after verification). Urgency and authority are classic social engineering signs; log the call. 2. Describe: raise from 2016 to 2025 functional level for new features; risk: irreversible in practice, all DCs must run 2025. Plan: check every DC's version (`Get-ADDomainController -Filter * | Select-Object Name, OperatingSystem`), replication health, a fresh system-state backup, test in the lab, schedule a quiet window, `Set-ADDomainMode`, verify with `Get-ADDomain`, check replication and sign-in, record the change. Rollback: restore from backup in a forest-recovery-style procedure only (so rely on the testing).

## Summary

- Joiners, movers and leavers follow written, repeatable processes, removing access as carefully as granting it.
- Common tickets have known steps; always verify identity and use groups.
- Use a simple change process with testing and rollback plans; pre-approve standard changes.
- Keep short, current documentation and generate reports automatically.

## Key terms

- **Joiner-mover-leaver (JML):** The lifecycle processes for user accounts.
- **Privilege creep:** Gradual accumulation of unnecessary access.
- **Social engineering:** Manipulating people into giving access or information.
- **Change management:** Planning, approving and recording changes to reduce risk.
- **Runbook:** Step-by-step instructions for a routine or emergency task.
