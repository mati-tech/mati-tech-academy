---
title: File services and permissions
module: 3
position: 3
minutes: 30
objectives:
  - Create SMB shares and set share and NTFS permissions correctly
  - Calculate effective permissions and avoid common traps
  - Use DFS Namespaces, quotas and Access-based Enumeration
  - Map drives with Group Policy and protect files with shadow copies
skills: [windows-server-administration, active-directory]
sources:
  - title: "Microsoft Learn: SmbShare PowerShell module"
    url: https://learn.microsoft.com/en-us/powershell/module/smbshare/
  - title: "Microsoft Learn: DFS Namespaces overview"
    url: https://learn.microsoft.com/en-us/windows-server/storage/dfs-namespaces/dfs-overview
  - title: "Microsoft Learn: icacls"
    url: https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/icacls
---

## Why this matters

Shared folders hold an organisation's documents: exam papers, patient letters, contracts, budgets. Wrong permissions mean either people can't work, or confidential files are open to everyone. Ransomware also spreads through shares, so tight permissions and recoverable versions are essential.

## Two layers of permissions

Access over the network passes **two** checks; the **most restrictive** wins:

- **Share permissions** (on the share): Read, Change, Full Control. Simple and coarse.
- **NTFS permissions** (on files and folders): Read, Read & Execute, List, Write, Modify, Full Control, plus special permissions. Also apply to local access.

The common practice: set share permissions to **Everyone: Full Control** (or Authenticated Users: Change) and control access precisely with **NTFS permissions**. That way there's one place to look.

## Creating a share

```powershell
New-Item -Path "D:\Shares\Finance" -ItemType Directory

New-SmbShare -Name "Finance" -Path "D:\Shares\Finance" `
    -FullAccess "CORP\Domain Admins" -ChangeAccess "CORP\Domain Users" `
    -FolderEnumerationMode AccessBased -CachingMode None

Get-SmbShare
Get-SmbShareAccess -Name "Finance"
```

**Access-based Enumeration (ABE)** hides folders users can't open, so people only see what they can use.

## NTFS permissions

Use **groups** (domain local groups, AGDLP) and remove broad entries inherited from the drive root:

```powershell
# remove inheritance (keep a copy of the current entries), then set exactly what we want
icacls "D:\Shares\Finance" /inheritance:d
icacls "D:\Shares\Finance" /remove:g "CORP\Domain Users" "BUILTIN\Users"
icacls "D:\Shares\Finance" /grant:r "CORP\DL-FinanceShare-Modify:(OI)(CI)M" "CORP\DL-FinanceShare-Read:(OI)(CI)RX"
icacls "D:\Shares\Finance"
```

`(OI)(CI)` means the entry is inherited by files and subfolders; `M` is Modify, `RX` read and execute. Keep **SYSTEM** and **Administrators** with Full Control so backups and administration work.

Rules of thumb:

- Give users **Modify**, not Full Control (Full Control lets them change permissions and take ownership).
- **Deny** entries are rarely needed and override allows; prefer not granting access.
- Set permissions high in the folder tree and let them inherit; avoid per-file permissions.
- Permissions are cumulative across a user's groups (except Deny).

**Effective access:** in folder Properties → Security → Advanced → Effective Access, select a user to see the result of all their groups.

## DFS Namespaces

Users shouldn't need to know which server holds a share. A **DFS namespace** gives one path that points to shares on any server:

```text
\\corp.mati-tech.info\Shares\Finance  →  \\SRV01\Finance
\\corp.mati-tech.info\Shares\Teaching →  \\SRV02\Teaching
```

When you move a share to a new server, you update the namespace target; users' paths stay the same. **DFS Replication** can keep copies of folders in sync between sites (and also replicates SYSVOL between DCs).

## Quotas and file screens

**File Server Resource Manager (FSRM)** sets folder quotas (for example 5 GB per home folder) and file screens (block `.exe` or known ransomware extensions in shares), and sends storage reports.

```powershell
Install-WindowsFeature FS-Resource-Manager -IncludeManagementTools
New-FsrmQuota -Path "D:\Shares\Home" -Size 5GB -Description "Home folder limit"
```

## Drive maps with Group Policy

User Configuration → Preferences → Windows Settings → **Drive Maps**: action Update, location `\\corp.mati-tech.info\Shares\Finance`, letter `F:`, with item-level targeting "security group GG-Finance-Staff". Users get their drives at sign-in, no scripts needed.

## Recovering files

- **Shadow Copies (Previous Versions):** snapshots of a volume a few times a day; users can restore their own files from Properties → Previous Versions. Enable on the data volume (`vssadmin`, or the volume's Shadow Copies tab). Not a backup: they live on the same disk.
- **Backups** off the server (module 5) for real recovery, including from ransomware.

## Common mistakes

- **Everyone: Full Control on NTFS** "to fix access problems".
- **Granting permissions to individual users.**
- **Removing SYSTEM or Administrators**, which breaks backups.
- **Hard-coding server names** in users' shortcuts and scripts instead of a DFS path.

## Try it

1. The share permission on `Reports` is Read for Domain Users; NTFS gives `GG-Analysts` Modify. An analyst can't save files over the network. Why?
2. Design permissions for a `HR` folder: HR staff edit everything, managers read only the `Policies` subfolder, nobody else sees anything.

Possible answers: 1. The most restrictive of share and NTFS permissions applies: share Read blocks writing. Set the share to Change or Full Control for Authenticated Users and control access with NTFS. 2. Share: Authenticated Users Change (or Full), with ABE. NTFS on `HR`: disable inheritance, SYSTEM and Administrators Full Control, `DL-HR-Modify` Modify (containing `GG-HR-Staff`). On `HR\Policies`: add `DL-HRPolicies-Read` RX (containing `GG-Managers`), and for managers to reach it, grant that group "Traverse folder / List folder" on `HR` for "This folder only" (or publish Policies as its own share).

## Summary

- Network access passes share and NTFS permissions; the most restrictive wins; manage access with NTFS.
- Grant Modify to domain local groups, inherit from the top, avoid Deny and per-user entries, keep SYSTEM and Administrators.
- DFS namespaces hide server names; FSRM adds quotas and file screens; ABE hides inaccessible folders.
- Map drives with Group Policy Preferences; use shadow copies plus real backups for recovery.

## Key terms

- **SMB share:** A folder shared over the network with the Server Message Block protocol.
- **NTFS permissions:** File-system permissions on files and folders.
- **Inheritance:** Permissions flowing from a folder to its contents.
- **Access-based Enumeration:** Hiding items users don't have access to.
- **DFS Namespace:** A virtual folder tree pointing to shares on different servers.
- **Shadow copy:** A point-in-time snapshot of a volume for restoring previous versions.
