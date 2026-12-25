---
title: Memory forensics
module: 4
position: 1
minutes: 45
objectives:
  - Explain what memory reveals
  - Analyse processes and connections with Volatility
  - Find artefacts in memory images
skills: [forensic-artefact-analysis]
sources:
  - title: "Volatility 3 documentation"
    url: https://volatility3.readthedocs.io/
  - title: "Michael Hale Ligh et al.: The Art of Memory Forensics"
    url: https://www.wiley.com/en-us/The+Art+of+Memory+Forensics-p-9781118825099
  - title: "Linux man page: proc(5), /proc/pid/maps and mem"
    url: https://man7.org/linux/man-pages/man5/proc.5.html
---

## Why this matters

Modern attacks increasingly live only in memory: PowerShell loaded straight from the network, code injected into legitimate processes, malware that deletes its file after starting. Disk forensics may find nothing, while a **memory image** shows every running process, its command line, network connections, loaded modules, injected code, and often decrypted data and keys that never touch the disk. Memory is also the most volatile evidence (lesson 1.3), so knowing what it holds explains why responders capture it first.

## What memory contains

- **Processes and threads**: names, PIDs, parent-child relationships, start times, command lines, owners.
- **Network connections and sockets**, including those of hidden processes.
- **Loaded DLLs and kernel modules**, handles to files and registry keys.
- **Injected or unpacked code**: executable memory regions not backed by files.
- **Data**: typed commands, clipboard, chat and email fragments, URLs, passwords and encryption keys (BitLocker/FileVault keys, cached credentials).

## Analysing with Volatility 3

Volatility parses kernel structures in a memory image to list these. Typical commands (Windows image shown; Linux and macOS have equivalent plugins):

```text
vol -f memdump.raw windows.info                 # OS version, build, capture time
vol -f memdump.raw windows.pstree               # process tree: look for odd parents (WINWORD.EXE -> powershell.exe)
vol -f memdump.raw windows.cmdline              # command lines of every process
vol -f memdump.raw windows.netscan              # TCP/UDP connections and listeners, with owning PIDs
vol -f memdump.raw windows.malfind              # executable, non-file-backed regions (injected code)
vol -f memdump.raw windows.dlllist --pid 4312   # modules loaded by one process
vol -f memdump.raw windows.dumpfiles --pid 4312 # extract files cached in memory
```

Compare `pslist` (walks the kernel's active process list) with `psscan` (scans memory for process structures): a process in `psscan` but not `pslist` may have been hidden by a rootkit (or has exited). Volatility needs symbol tables for the exact OS build; it downloads Windows symbols automatically and needs prepared ones for Linux kernels.

## Seeing what memory holds

Full memory images need capture tools and Volatility, which aren't available in this environment. The same principle can be shown directly on Linux by reading one process's memory through `/proc/<pid>/maps` and `/proc/<pid>/mem` (which is how some acquisition tools work). A child process builds a secret key, a URL and an encoded command at runtime, values that appear nowhere on disk in that form:

```python
import subprocess, re, sys, time
from collections import Counter
code = """
import time
key = 'VaultKey=' + 'Zx9-' + 'c0ffee-4471'                    # assembled at runtime, never written to disk
url = 'https://' + 'exfil.example-drop.net' + '/upload?id=ana'
cmd = 'powershell -enc ' + 'SQBFAFgA' * 3
time.sleep(30)"""
child = subprocess.Popen([sys.executable, "-c", code], env={"PATH": "/usr/bin"})
time.sleep(1)

regions = []
for line in open(f"/proc/{child.pid}/maps"):                     # which address ranges exist and are readable
    fields = line.split()
    if fields[1].startswith("r"):
        start, end = (int(x, 16) for x in fields[0].split("-"))
        regions.append((start, end, fields[5] if len(fields) > 5 else "[anonymous]"))
dump = bytearray()
with open(f"/proc/{child.pid}/mem", "rb") as mem:                  # acquire: read each readable region
    for start, end, _ in regions:
        try: mem.seek(start); dump += mem.read(end - start)
        except OSError: pass
child.kill()
print(f"acquired {len(regions)} regions, {len(dump) / 1e6:.1f} MB of process memory")

print("secrets:", sorted(set(m.group().decode() for m in re.finditer(rb"VaultKey=[\w-]{8,}", dump))))
print("encoded commands:", sorted(set(m.group().decode() for m in re.finditer(rb"powershell -enc \w+", dump))))
domains = Counter(m.group(1).decode() for m in re.finditer(rb"https?://([\w.-]+\.[a-z]{2,})", dump))
print("domains seen in memory:", sorted(domains))
```

```text
acquired 55 regions, 36.4 MB of process memory
secrets: ['VaultKey=Zx9-c0ffee-4471']
encoded commands: ['powershell -enc SQBFAFgASQBFAFgASQBFAFgA']
domains seen in memory: ['bugs.launchpad.net', 'exfil.example-drop.net', 'github.com', 'peps.python.org', 'www.python.org', 'www.w3.org']
```

The fully assembled key and command exist only in memory (the code on the command line holds only the pieces). Among the domains, most are harmless noise from the Python runtime's own strings, which is typical: memory triage produces many hits, and the analyst separates known-good from the suspicious `exfil.example-drop.net`. On a real case, these hits would be tied to the owning process and timeline through Volatility.

## Common mistakes

- **Shutting down before capturing memory.**
- **Capturing with heavy tools** that overwrite much of memory; use small, trusted acquisition tools.
- **Missing the page file and hibernation file** (`pagefile.sys`, `hiberfil.sys`), which hold memory pages too.
- **Trusting `pslist` alone**, missing hidden processes.
- **Treating string hits as conclusions** without linking them to processes.

## Try it

A memory image shows `svchost.exe` (PID 4312) with parent `explorer.exe`, a command line of `svchost.exe` with no `-k` argument, an outbound connection to an unknown IP on port 443, and `malfind` reports an executable region starting with `MZ`. Interpret.

Possible answer: genuine `svchost.exe` is started by `services.exe` with a `-k <group>` argument and runs from `System32`; a parent of `explorer.exe` and no `-k` strongly suggests a malicious process masquerading as svchost. The `MZ` region flagged by malfind is a PE file in memory not backed by a file on disk: likely injected or reflectively loaded code. Next: dump the process and region (`windows.dumpfiles`, `malfind --dump`), check the executable path (`dlllist`), hash and analyse the dump, look up the IP, and find how it started (prefetch, event 4688, the timeline).

## Summary

- Memory holds processes, command lines, connections, modules, injected code and sensitive data that may never reach disk.
- Volatility 3 parses memory images: pstree, cmdline, netscan, malfind and psscan versus pslist are core techniques.
- Capture memory first and with care, include page and hibernation files, and link string hits to processes and timelines.

## Key terms

- **Memory image:** A copy of a system's physical memory.
- **Volatility:** Open-source framework for memory analysis.
- **Process injection:** Running code inside another process.
- **malfind:** Volatility plugin finding suspicious executable memory regions.
- **pslist / psscan:** Listing processes by kernel lists versus scanning memory.
