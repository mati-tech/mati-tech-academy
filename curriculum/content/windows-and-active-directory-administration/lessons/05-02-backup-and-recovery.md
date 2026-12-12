---
title: Backup and recovery
module: 5
position: 2
minutes: 30
objectives:
  - Plan backups with the 3-2-1 rule, RPO and RTO
  - Back up servers and domain controller system state
  - Restore deleted AD objects with the Recycle Bin
  - Describe authoritative restore and forest recovery
skills: [windows-server-administration, active-directory]
sources:
  - title: "Microsoft Learn: Active Directory Recycle Bin"
    url: https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/active-directory-recycle-bin
  - title: "Microsoft Learn: wbadmin start systemstatebackup"
    url: https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/wbadmin-start-systemstatebackup
  - title: "Microsoft Learn: Active Directory Forest Recovery Guide"
    url: https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-guide
---

## Why this matters

Hardware fails, people delete the wrong OU, and ransomware encrypts servers and backups that are reachable from the network. Organisations that recover in hours instead of weeks are the ones that had offline backups, knew how to restore, and had practised.

## Plan first

- **RPO (Recovery Point Objective):** how much data can you lose? (24 hours → daily backups; 1 hour → hourly.)
- **RTO (Recovery Time Objective):** how quickly must the service be back?
- **3-2-1 rule:** 3 copies, on 2 different media, 1 off-site; and today **at least one offline or immutable** copy that ransomware with admin rights can't delete.
- Back up what matters: file servers, application data and databases (with application-aware backups), DC system state, GPOs, DHCP configuration, certificates, and configuration of network devices.
- **Test restores** regularly; an untested backup is a hope, not a plan.

Backup software ranges from built-in **Windows Server Backup** to Veeam, Azure Backup, Commvault and others. Keep backup servers and accounts **separate from the domain** they protect (or at least in tier 0 with MFA), so a domain compromise doesn't also destroy backups.

## Domain controller backups

With two or more healthy DCs, a failed DC is usually **rebuilt** (install Windows, promote, replicate) rather than restored. But you need backups for logical disasters (mass deletion, corruption, ransomware on all DCs).

```powershell
Install-WindowsFeature Windows-Server-Backup
wbadmin start systemstatebackup -backupTarget:E: -quiet
wbadmin get versions
```

**System state** includes the AD database, SYSVOL, registry and boot files. Back up at least one DC per domain daily. Backups older than the **tombstone lifetime** (180 days) can't be used to restore AD.

Also export GPOs (`Backup-GPO -All`), and DHCP (`Export-DhcpServer -File C:\Backup\dhcp.xml -Leases`).

## The AD Recycle Bin

Turn it on once (it can't be turned off):

```powershell
Enable-ADOptionalFeature -Identity "Recycle Bin Feature" -Scope ForestOrConfigurationSet -Target "corp.mati-tech.info"
```

Then deleted objects keep **all** their attributes and group memberships for the deleted-object lifetime (180 days by default) and can be restored online, with no DC restart:

```powershell
Get-ADObject -Filter "isDeleted -eq `$true -and Name -like '*Sara*'" -IncludeDeletedObjects -Properties LastKnownParent |
    Select-Object Name, LastKnownParent

Get-ADObject -Filter "isDeleted -eq `$true -and Name -like '*Sara*'" -IncludeDeletedObjects | Restore-ADObject

# a deleted OU with its contents: restore the OU first, then its children
```

The Active Directory Administrative Center (`dsac.exe`) has a graphical Deleted Objects view.

Prevention helps too: "Protect object from accidental deletion" on OUs (on by default for OUs created in the console).

## Restoring from backup

- **Non-authoritative restore:** restore a DC's system state in **DSRM**; it then receives newer changes from the other DCs. Used when a single DC's database is damaged.
- **Authoritative restore:** after a non-authoritative restore, mark specific objects (or an OU) as authoritative with `ntdsutil`, so they replicate **to** the other DCs, bringing back deleted objects when the Recycle Bin wasn't enabled.
- **Forest recovery:** when all DCs are compromised or corrupted (for example ransomware). Follow Microsoft's Forest Recovery Guide: restore one DC per domain from a clean backup in an isolated network, clean up, then rebuild the rest. Practise this in a lab; it's complex and stressful under pressure.

## Ransomware readiness

- Offline or immutable backups, tested.
- A clean, documented way to rebuild: installation media, licences, configuration exports, network diagrams, a printed contact list.
- Know the order: network and identity first (DCs, DNS), then core services, then applications.
- After an AD compromise, reset the **krbtgt** account password **twice** (with replication in between) and all privileged and service account passwords.

## Common mistakes

- **Backups on the same server or reachable with the same domain admin password.**
- **Never testing a restore.**
- **Recycle Bin not enabled** until after the first accident.
- **Restoring an old DC from a snapshot** (VM checkpoint) instead of proper system-state restore, causing USN rollback (modern hypervisors with VM-GenerationID reduce but don't remove the risk).

## Try it

1. A help desk technician accidentally deleted the OU `Herat` with 40 users. The Recycle Bin is enabled. How do you recover?
2. What RPO and RTO would you propose for a school's file server, and what backup schedule follows?

Possible answers: 1. Find the deleted OU and its children with `Get-ADObject -IncludeDeletedObjects`, restore the OU first, then the users (whose `LastKnownParent` is the OU), and check group memberships and that the users can sign in; afterwards protect OUs from accidental deletion and review the technician's permissions. 2. For example RPO 24 hours and RTO 1 working day: nightly backups to a backup server plus a weekly offline or immutable copy off-site, shadow copies during the day for quick self-service restores, and a quarterly test restore.

## Summary

- Plan with RPO, RTO and 3-2-1 including an offline or immutable copy; test restores; protect backup systems from domain compromise.
- Back up DC system state daily; rebuild single failed DCs; keep GPO and DHCP exports.
- Enable the AD Recycle Bin and restore deleted objects online.
- Know non-authoritative, authoritative and forest recovery, and practise in a lab.

## Key terms

- **RPO / RTO:** Maximum acceptable data loss / downtime.
- **3-2-1 rule:** Three copies, two media, one off-site.
- **System state:** The set of OS components including the AD database and SYSVOL.
- **AD Recycle Bin:** Feature that keeps deleted objects restorable with all attributes.
- **Authoritative restore:** Marking restored objects to replicate to other DCs.
- **krbtgt:** The account whose key signs all Kerberos tickets in a domain.
