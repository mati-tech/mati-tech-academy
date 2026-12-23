---
title: Digital forensics basics
module: 5
position: 1
minutes: 30
objectives:
  - Preserve evidence and chain of custody
  - Collect volatile data in the right order
  - Build a timeline
skills: [security-investigation-forensics]
sources:
  - title: "RFC 3227: Guidelines for evidence collection and archiving"
    url: https://datatracker.ietf.org/doc/html/rfc3227
  - title: "NIST SP 800-86: Integrating forensic techniques into incident response"
    url: https://csrc.nist.gov/pubs/sp/800/86/final
  - title: "Plaso (log2timeline) documentation"
    url: https://plaso.readthedocs.io/
---

## Why this matters

To answer "how did they get in, what did they do, and what did they take?", you need evidence that's complete, reliable and, if lawyers or police get involved, admissible. Careless handling (rebooting, browsing the disk, copying files without records) can destroy exactly what you need.

## Principles

- **Preserve first**: capture before you change. Work on **copies**, never the original.
- **Integrity**: hash evidence (SHA-256) at collection and verify the hash later; use write blockers for physical disks.
- **Chain of custody**: record who collected each item, when, how, where it's stored and every hand-over.
- **Documentation**: notes with times (UTC), commands run, and why.
- **Minimise footprint**: every action on a live system changes it; use trusted tools from external media or your EDR.

## Order of volatility

RFC 3227 says to collect the most volatile evidence first, because it disappears soonest:

1. CPU registers and cache (rarely practical).
2. **Memory (RAM)**: running processes, network connections, decrypted data, injected code, credentials. Tools: WinPmem, DumpIt, LiME (Linux), or EDR memory capture.
3. **Network state**: connections, ARP and routing tables.
4. **Running processes and logged-in users.**
5. **Temporary files.**
6. **Disk**: full image (FTK Imager, `dd`/`dcfldd`) or targeted artefact collection (KAPE, Velociraptor).
7. **Remote logs and monitoring data** (SIEM, cloud), which may roll over.
8. Backups and archives.

In practice, full disk images are slow; **triage collection** of key artefacts (event logs, registry hives, prefetch, browser history, `$MFT`, scheduled tasks, Amcache) from many machines is common, with full images for the most important ones.

## Key Windows artefacts

| Artefact | Tells you |
|---|---|
| Event logs (`.evtx`) | Logons, processes, services, PowerShell |
| Prefetch | Programs that ran and when (workstations) |
| Amcache, Shimcache | Evidence of executables present or run |
| Registry (Run keys, UserAssist, ShellBags) | Persistence, programs used, folders browsed |
| `$MFT` and USN journal | File creation, modification, deletion times |
| Browser history | Downloads, visited sites |
| SRUM | Per-app network usage over weeks |

## Building a timeline

A **timeline** merges timestamps from many sources into one ordered story. Tools such as **Plaso/log2timeline** build "super timelines"; Timesketch helps teams analyse them. The idea in miniature:

```python
import hashlib
from datetime import datetime

evidence = b"...bytes of a collected event log file..."
print("SHA-256 at collection:", hashlib.sha256(evidence).hexdigest()[:32], "...")

sources = {
    "proxy": [("2026-12-22T08:41:10Z", "anna downloaded invoice.docm from invoice-pay-2026.top")],
    "sysmon": [("2026-12-22T08:42:03Z", "WINWORD.EXE started powershell.exe -enc ..."),
               ("2026-12-22T08:42:09Z", "powershell.exe connected to 203.0.113.9:80"),
               ("2026-12-22T08:43:30Z", "schtasks.exe created task 'Updater'")],
    "security_log": [("2026-12-22T09:15:44Z", "4624 type 3 logon to FILE-01 as anna from FIN-07")],
    "mft": [("2026-12-22T08:42:11Z", "created C:\\Users\\anna\\AppData\\Local\\Temp\\upd.dll")],
    "email": [("2026-12-22T08:38:55Z", "anna received 'Invoice Q4' from billing@invoice-pay-2026.top")],
}
timeline = sorted((datetime.fromisoformat(t.replace("Z", "+00:00")), src, what) for src, items in sources.items() for t, what in items)
for t, src, what in timeline:
    print(f"{t:%H:%M:%S}  {src:13} {what}")
```

```text
SHA-256 at collection: 41e520a4f96f01304b02f6a396f5ac44 ...
08:38:55  email         anna received 'Invoice Q4' from billing@invoice-pay-2026.top
08:41:10  proxy         anna downloaded invoice.docm from invoice-pay-2026.top
08:42:03  sysmon        WINWORD.EXE started powershell.exe -enc ...
08:42:09  sysmon        powershell.exe connected to 203.0.113.9:80
08:42:11  mft           created C:\Users\anna\AppData\Local\Temp\upd.dll
08:43:30  sysmon        schtasks.exe created task 'Updater'
09:15:44  security_log  4624 type 3 logon to FILE-01 as anna from FIN-07
```

Read in order, the timeline tells the story: phishing email, download, macro, PowerShell, C2, dropped DLL, persistence, then lateral movement to the file server about half an hour later. All timestamps must be in one time zone (UTC), and beware of attackers **timestomping** (faking file times).

## When to call specialists

Bring in professional DFIR responders (through an IR retainer) for incidents likely to involve law enforcement, litigation, regulators, insurance claims or nation-state attackers, and when your team lacks capacity. Their findings may need to stand up in court.

## Common mistakes

- **Rebooting or shutting down**, losing memory.
- **Browsing the suspect disk directly**, changing access times.
- **No hashes or chain of custody.**
- **Mixed time zones** in a timeline.
- **Running the attacker's tools** or opening malware outside an isolated lab.

## Try it

A server suspected of running malware is still powered on. List the first four collection steps in order.

Possible answer: (1) contain it on the network (EDR isolation) without powering off; (2) capture memory with a trusted tool to external storage and hash it; (3) record network connections, processes and logged-on users (or let the EDR collect them); (4) collect triage artefacts (event logs, registry hives, `$MFT`, scheduled tasks, web or application logs), then decide whether a full disk image is needed. Document everything with UTC times and hashes.

## Summary

- Preserve evidence before changing anything; work on copies, hash everything and keep a chain of custody.
- Collect in order of volatility: memory and network state first, then disk and logs.
- Build UTC timelines from many artefacts to reconstruct the attack, and call specialists for legally sensitive cases.

## Key terms

- **Chain of custody:** Documentation of evidence handling from collection onwards.
- **Order of volatility:** Collecting the most short-lived evidence first.
- **Memory image:** A copy of a system's RAM.
- **Triage collection:** Gathering key artefacts instead of full disk images.
- **Super timeline:** A merged timeline of timestamps from many sources.
- **Timestomping:** Faking file timestamps to mislead investigators.
