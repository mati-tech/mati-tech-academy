---
title: Windows artefacts
module: 3
position: 1
minutes: 45
objectives:
  - Find evidence in the registry and event logs
  - Use prefetch, LNK and jump lists
  - Trace program execution and logons
skills: [forensic-artefact-analysis]
sources:
  - title: "SANS: Windows forensic analysis poster"
    url: https://www.sans.org/posters/windows-forensic-analysis/
  - title: "Microsoft: Audit logon events (event IDs 4624 and 4625)"
    url: https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/basic-audit-logon-events
  - title: "Eric Zimmerman's forensic tools"
    url: https://ericzimmerman.github.io/
---

## Why this matters

Most corporate laptops and many servers run Windows, and Windows records a remarkable amount about what happened on it: which programs ran and when, which files and folders were opened, which USB devices were connected, who logged on and how. Knowing where these **artefacts** live, and what each one can and can't prove, lets an examiner answer "did this user run this program?" or "was this USB drive connected, and what was opened from it?" with evidence from several independent sources.

## Key artefacts

| Question | Artefacts |
|---|---|
| Was a program run? | **Prefetch** (`C:\Windows\Prefetch\*.pf`: run count, last 8 run times), **Amcache.hve** and **ShimCache** (presence and metadata), **UserAssist** (GUI programs per user, with counts), **SRUM** (resource usage per app, about 30 days), event 4688 (process creation, if audited) |
| Which files and folders were opened? | **LNK files** (`Recent`), **jump lists**, **shellbags** (folders browsed, including on removable and network drives), Office MRU lists, `RecentDocs` |
| Which USB devices were connected? | `SYSTEM\CurrentControlSet\Enum\USBSTOR`, `MountedDevices`, `Windows Portable Devices`, `setupapi.dev.log`, event logs (Partition/Diagnostic 1006) |
| Who logged on, when and how? | Security event log: 4624 (success, with **logon type**: 2 interactive, 3 network, 10 remote desktop), 4625 (failure), 4634/4647 (logoff), 4672 (admin privileges), 4720 (account created) |
| Persistence and tampering? | Run keys, services (event 7045), scheduled tasks (4698), 1102 (security log cleared) |
| Deleted or older versions? | `$Recycle.Bin`, volume shadow copies, `$UsnJrnl`, `$LogFile` |

The **registry** is stored in hive files: `SYSTEM`, `SOFTWARE`, `SAM`, `SECURITY` in `C:\Windows\System32\config`, and per user `NTUSER.DAT` and `UsrClass.dat`. Tools: Registry Explorer and RECmd, PECmd (prefetch), LECmd and JLECmd (LNK and jump lists), EvtxECmd (event logs), and collection tools like KAPE and Velociraptor.

## Decoding UserAssist

Some artefacts are obfuscated. UserAssist value names are **ROT13**-encoded program paths, with a binary value holding the run count and last run time (a Windows FILETIME: 100-nanosecond intervals since 1601):

```python
import codecs, struct, datetime as dt
def filetime(ft): return dt.datetime(1601, 1, 1, tzinfo=dt.timezone.utc) + dt.timedelta(microseconds=ft // 10)
# values as exported from NTUSER.DAT\Software\Microsoft\Windows\CurrentVersion\Explorer\UserAssist\{CEBFF5CD-...}\Count
def make_value(count, when):   # Windows 7+ layout: run count at offset 4, last run FILETIME at offset 60 (72 bytes)
    ft = int((when - dt.datetime(1601, 1, 1, tzinfo=dt.timezone.utc)).total_seconds() * 10_000_000)
    v = bytearray(72); struct.pack_into("<I", v, 4, count); struct.pack_into("<Q", v, 60, ft); return bytes(v)
exported = {
    "{1NP14R77-02R7-4R5Q-O744-2RO1NR5198O7}\\abgrcnq.rkr": make_value(31, dt.datetime(2026, 11, 27, 9, 3, tzinfo=dt.timezone.utc)),
    "P:\\Hfref\\nan\\Qbjaybnqf\\JvaFPC.rkr": make_value(2, dt.datetime(2026, 11, 29, 16, 48, tzinfo=dt.timezone.utc)),
    "{6Q809377-6NS0-444O-8957-N3773S02200R}\\7-Mvc\\7mSZ.rkr": make_value(5, dt.datetime(2026, 11, 29, 16, 52, tzinfo=dt.timezone.utc)),
}
for name, value in exported.items():
    count, = struct.unpack_from("<I", value, 4); last, = struct.unpack_from("<Q", value, 60)
    print(f"{codecs.decode(name, 'rot_13'):58} runs={count:<3} last={filetime(last):%Y-%m-%d %H:%M} UTC")
```

```text
{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\notepad.exe         runs=31  last=2026-11-27 09:03 UTC
C:\Users\ana\Downloads\WinSCP.exe                          runs=2   last=2026-11-29 16:48 UTC
{6D809377-6AF0-444B-8957-A3773F02200E}\7-Zip\7zFM.exe      runs=5   last=2026-11-29 16:52 UTC
```

Decoded, the values show the user ran Notepad often, then on 29 November ran **WinSCP from the Downloads folder** (a file-transfer tool) and 7-Zip four minutes later. The GUIDs are Windows' known-folder IDs (System32 and Program Files). On its own this shows execution by that user account; combined with WinSCP's own logs, network logs and file access artefacts it can show what was transferred.

## Analysing logon events

The example parses exported Security log events (as EvtxECmd or `Get-WinEvent` produce) to find a password-guessing attack followed by a successful remote logon:

```python
from collections import Counter
events = [  # (time UTC, event ID, account, logon type, source IP)
    ("2026-11-29 02:10:05", 4625, "administrator", 10, "185.220.101.7"), ("2026-11-29 02:10:09", 4625, "administrator", 10, "185.220.101.7"),
    ("2026-11-29 02:10:14", 4625, "admin", 10, "185.220.101.7"), ("2026-11-29 02:10:20", 4625, "svc_backup", 10, "185.220.101.7"),
    ("2026-11-29 02:11:02", 4624, "svc_backup", 10, "185.220.101.7"), ("2026-11-29 02:11:03", 4672, "svc_backup", None, None),
    ("2026-11-29 02:14:40", 7045, "svc_backup", None, None), ("2026-11-29 02:31:57", 1102, "svc_backup", None, None),
    ("2026-11-29 08:58:11", 4624, "m.karimi", 2, "-"),
]
NAMES = {4624: "logon success", 4625: "logon failure", 4672: "admin privileges assigned", 7045: "service installed", 1102: "SECURITY LOG CLEARED"}
fails = Counter(ip for _, eid, _, _, ip in events if eid == 4625)
print("failed logons by source:", dict(fails))
for t, eid, acct, ltype, ip in events:
    if eid == 4624 and ip in fails:
        print(f"{t}  SUCCESS after {fails[ip]} failures from {ip}: {acct}, logon type {ltype} (remote desktop)")
for t, eid, acct, _, _ in events:
    if eid in (4672, 7045, 1102): print(f"{t}  {eid} {NAMES[eid]} ({acct})")
```

```text
failed logons by source: {'185.220.101.7': 4}
2026-11-29 02:11:02  SUCCESS after 4 failures from 185.220.101.7: svc_backup, logon type 10 (remote desktop)
2026-11-29 02:11:03  4672 admin privileges assigned (svc_backup)
2026-11-29 02:14:40  7045 service installed (svc_backup)
2026-11-29 02:31:57  1102 SECURITY LOG CLEARED (svc_backup)
```

The pattern (failures across several account names from one IP, then success for `svc_backup` over RDP, admin rights, a new service and the log being cleared) tells a clear story, and the log-clearing event itself is evidence. Clearing removes earlier events from this log, so look for copies forwarded to a SIEM, other logs (RDP's `TerminalServices` logs, Sysmon) and the other artefacts above.

## Common mistakes

- **Relying on one artefact** where several can corroborate.
- **Misreading ShimCache** as proof of execution (it often only shows presence).
- **Ignoring logon types** (a type 3 network logon is not someone at the keyboard).
- **Forgetting per-user hives** of other accounts on the machine.
- **Not checking for forwarded logs** after a local log is cleared.

## Try it

You need to show that a specific USB drive (serial 4C530001) was connected to a laptop and that a folder on it was browsed by user `m.karimi`. Which artefacts would you use?

Possible answer: `SYSTEM\...\USBSTOR` (device and serial, first install), `setupapi.dev.log` (first connection time), `MountedDevices` and Windows Portable Devices (drive letter and volume name), event logs (Partition/Diagnostic 1006 or Kernel-PnP for connection times), and in `m.karimi`'s `UsrClass.dat` the **shellbags** showing the folder path on that drive letter or volume, plus **LNK files and jump lists** in their profile pointing to files on the drive (which record the volume serial number and label). Matching serials and times across these ties the device, folder and user together.

## Summary

- Windows records program execution (prefetch, Amcache, UserAssist, SRUM), file and folder access (LNK, jump lists, shellbags), USB history (registry, setupapi) and logons (Security events).
- Some artefacts need decoding (ROT13 names, FILETIME values) and careful interpretation (presence versus execution).
- Corroborate across independent artefacts and logs, and treat log clearing as evidence itself.

## Key terms

- **Registry hive:** A file storing part of the Windows registry.
- **Prefetch:** Files recording program execution to speed start-up.
- **Shellbags:** Registry records of folders viewed in Explorer.
- **LNK file / jump list:** Shortcut records of opened files.
- **Logon type:** The way a user authenticated (interactive, network, remote).
- **FILETIME:** Windows timestamp in 100 ns intervals since 1601.
