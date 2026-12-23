---
title: File sharing services
module: 3
position: 3
minutes: 35
objectives:
  - Configure SMB and NFS shares
  - Manage permissions
  - Troubleshoot access and performance
skills: [core-network-services, network-troubleshooting]
sources:
  - title: "Microsoft Learn: SMB overview"
    url: https://learn.microsoft.com/en-us/windows-server/storage/file-server/file-server-smb-overview
  - title: "Samba documentation: smb.conf"
    url: https://www.samba.org/samba/docs/current/man-html/smb.conf.5.html
  - title: "man7.org: exports(5)"
    url: https://man7.org/linux/man-pages/man5/exports.5.html
---

## Why this matters

Shared drives remain the backbone of many offices: department folders, scanned documents, engineering files, home directories. Access problems ("I can't open the Finance folder") are among the most frequent tickets, and file servers are a favourite target for ransomware. Knowing how SMB and NFS work, and how permissions combine, lets you fix access quickly and keep shares secure.

## SMB and NFS

| | SMB (Windows, Samba) | NFS (Unix/Linux) |
|---|---|---|
| Port | TCP 445 | TCP 2049 (NFSv4) |
| Authentication | Kerberos/NTLM with AD accounts | NFSv3: client IP + UID/GID trust; NFSv4: Kerberos (sec=krb5/krb5p) possible |
| Permissions | Share permissions + NTFS ACLs (or POSIX ACLs on Samba) | Export options + POSIX permissions/ACLs |
| Encryption | SMB 3 encryption, signing | krb5p, or TLS in newer implementations |
| Typical use | Office file shares, home folders, DFS namespaces | Linux servers, virtualisation storage, HPC |

Security essentials: **disable SMBv1** (used by WannaCry in 2017), require **SMB signing** (now default for many connections in Windows 11 24H2 and Windows Server 2025), never expose 445 to the internet, and prefer Kerberos over NTLM.

A Samba share and an NFS export:

```text
# /etc/samba/smb.conf (member of the AD domain)
[finance]
   path = /srv/shares/finance
   read only = no
   valid users = @"CORP\finance-users"
   smb encrypt = required
   vfs objects = acl_xattr

# /etc/exports
/srv/exports/builds  10.20.30.0/24(rw,sync,root_squash,sec=krb5)
/srv/exports/iso     10.20.0.0/16(ro,all_squash)
```

`root_squash` maps the client's root user to an anonymous user, so root on any client isn't root on the share; reload exports with `exportfs -ra` and check with `showmount -e server`.

## How Windows permissions combine

For access over the network, Windows checks **share permissions** and **NTFS permissions**; the effective access is the **more restrictive** of the two. Within NTFS, a user's rights are the union of what their account and groups are allowed, but an explicit **Deny** wins over Allow.

```python
LEVELS = ["none", "read", "modify", "full"]

def ntfs_effective(user_groups, aces):
    allowed, denied = set(), set()
    for principal, kind, level in aces:
        if principal in user_groups:
            if kind == "allow":
                allowed.update(LEVELS[1:LEVELS.index(level) + 1])   # allowing modify also allows read
            else:
                denied.update(LEVELS[LEVELS.index(level):])         # denying modify also denies full, but not read
    return max((r for r in allowed - denied), key=LEVELS.index, default="none")

def effective(user_groups, share_aces, ntfs_aces):
    share = ntfs_effective(user_groups, share_aces)
    ntfs = ntfs_effective(user_groups, ntfs_aces)
    return min(share, ntfs, key=LEVELS.index), share, ntfs

share = [("Everyone", "allow", "read"), ("finance-users", "allow", "modify")]
ntfs = [("finance-users", "allow", "modify"), ("finance-managers", "allow", "full"), ("auditors", "allow", "read"),
        ("contractors", "deny", "modify")]
users = {
    "olga (finance-users)": {"Everyone", "finance-users"},
    "ivan (finance-users, finance-managers)": {"Everyone", "finance-users", "finance-managers"},
    "anna (auditors)": {"Everyone", "auditors"},
    "pavel (finance-users, contractors)": {"Everyone", "finance-users", "contractors"},
    "kim (marketing)": {"Everyone", "marketing"},
}
for name, groups in users.items():
    eff, s, n = effective(groups, share, ntfs)
    print(f"{name:40} share {s:6} NTFS {n:6} -> effective {eff}")
```

```text
olga (finance-users)                     share modify NTFS modify -> effective modify
ivan (finance-users, finance-managers)   share modify NTFS full   -> effective modify
anna (auditors)                          share read   NTFS read   -> effective read
pavel (finance-users, contractors)       share modify NTFS read   -> effective read
kim (marketing)                          share read   NTFS none   -> effective none
```

Ivan is a manager with Full Control in NTFS but only gets Modify, because the share permission caps him; Pavel gets only Read because the Deny for contractors removes Modify; Kim sees nothing despite Everyone having Read on the share, because NTFS grants marketing nothing. A common practice is to set share permissions broadly (Authenticated Users: Full or Change) and manage access precisely with NTFS groups, following **AGDLP** (accounts in global groups, global groups in domain-local groups, permissions on domain-local groups).

## Troubleshooting

- **Can't connect at all**: name resolution, port 445 reachable (`Test-NetConnection server -Port 445`), SMB version mismatch (old devices needing SMBv1), firewall, time skew breaking Kerberos.
- **Access denied**: group membership (users must **log off and on** or renew their Kerberos ticket, `klist purge`, to pick up new groups), share vs NTFS permissions (use the Effective Access tab), Deny entries, inheritance broken on a subfolder.
- **Credentials prompts**: accessing by IP address (Kerberos needs a name; falls back to NTLM or fails), SPN problems, saved wrong credentials (`cmdkey /list`).
- **Slow**: opening large files over VPN, many small files, antivirus scanning on the server, SMB signing/encryption on old CPUs, oplocks with some applications, a congested or lossy link (lesson 5.3).
- **Linux/NFS**: `mount -v`, `showmount -e`, `rpcinfo -p` (v3), UID/GID mismatches between client and server (files owned by "nobody"), `root_squash` surprises.
- Server-side: `Get-SmbSession`, `Get-SmbOpenFile` (who has a file locked), `smbstatus` on Samba.

## Ransomware considerations

File shares are where ransomware does most damage. Limit write access to those who need it, monitor for mass file changes, keep **immutable or offline backups** and snapshots (Volume Shadow Copies, ZFS/Btrfs snapshots) that encrypted clients can't delete, and consider Controlled Folder Access and file screening.

## Common mistakes

- **Permissions granted to individual users** instead of groups.
- **SMBv1 still enabled** for an old copier.
- **Share exposed to the internet** or to all VPN users unnecessarily.
- **Forgetting that new group membership needs a new logon.**
- **NFS exports to `*`** with `no_root_squash`.

## Try it

You added Pavel to `finance-users` this morning, but he still gets "Access denied" on `\\files\finance`. What do you check?

Possible answer: whether his session has the new group: he needs to log off and on (or `klist purge` and reconnect) because group membership is in the Kerberos ticket issued at logon; check `whoami /groups`. If he has it, use Effective Access on the folder for his account: a Deny entry (for example for contractors), a broken inheritance on a subfolder, or a share permission that doesn't include his groups. Also confirm he's connecting by name, not IP.

## Summary

- SMB (TCP 445, AD authentication, share + NTFS permissions) and NFS (TCP 2049, export options + POSIX permissions, Kerberos in v4) serve files; disable SMBv1, sign/encrypt, never expose to the internet.
- Effective Windows access is the more restrictive of share and NTFS permissions, with explicit Deny winning; manage with groups (AGDLP).
- Troubleshoot connectivity, permissions, credentials, performance and NFS UID issues; protect shares against ransomware with least privilege, monitoring and immutable backups.

## Key terms

- **SMB:** Server Message Block, the Windows file sharing protocol.
- **NFS:** Network File System.
- **Share permissions / NTFS permissions:** Network-level / file-system-level access rules.
- **Explicit deny:** A rule that overrides allows.
- **root_squash:** NFS option mapping client root to an unprivileged user.
- **AGDLP:** A group nesting strategy for permissions in AD.
