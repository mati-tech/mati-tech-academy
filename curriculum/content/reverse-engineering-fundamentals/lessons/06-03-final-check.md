---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Plan a complete binary analysis
  - Show the course outcomes in a final quiz
skills: [binary-static-analysis, binary-dynamic-analysis, malware-triage-analysis]
sources:
  - title: "Ghidra"
    url: https://ghidra-sre.org/
  - title: "GDB documentation"
    url: https://sourceware.org/gdb/documentation/
---

## You've reached the end

You can now analyse compiled software without source: work legally and safely; read ELF structure, imports and protections; triage with strings and hashes; read x86-64 disassembly, calling conventions and control flow; use decompilers interactively; recover data structures; recognise optimisations and crypto constants; confirm behaviour with GDB, strace and instrumentation; patch your own binaries and interpose functions; reverse file formats; triage malware safely and write YARA rules; recognise obfuscation and anti-analysis; and apply these skills to firmware, mobile apps and vulnerability research with responsible disclosure. The final quiz checks the ideas; the capstone asks you to produce a full analysis report.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Work within legal limits in a safe lab; read ELF/PE structure; triage binaries |
| 2. Static analysis | Disassemble, find main, apply calling conventions, reconstruct control flow |
| 3. Decompilation and data | Use Ghidra interactively; recover structs; recognise optimisations and constants |
| 4. Dynamic analysis | Debug with GDB; trace with strace and Frida; patch and interpose |
| 5. Applied RE | Reverse formats and protocols; triage malware with IOCs and YARA; handle obfuscation |
| 6. Beyond | Analyse firmware and mobile apps; triage crashes; disclose responsibly |

## Plan a complete analysis

Before the quiz, plan an analysis of an unknown Linux binary `agent` found on a compromised server:

1. **Contain and record**: copy into the lab, record SHA-256, file type and where it was found.
2. **Triage**: `file`, `readelf`, entropy, strings (including wide and decoded strings with FLOSS), imports, reputation lookup by hash, capa.
3. **Static deep dive**: Ghidra; start from main and from interesting strings and imports (network, file, process functions); rename, retype, recover structures; identify crypto by constants.
4. **Dynamic confirmation**: strace with `-f` and a simulated network; GDB breakpoints on decryption and network functions to read configuration and C2 addresses; handle anti-debugging if present.
5. **Outputs**: IOCs (hashes, IPs, domains, paths, persistence), ATT&CK techniques, YARA rules tested on clean files, detection ideas for logs (Sigma), and remediation advice.
6. **Report**: executive summary, technical findings with evidence (addresses, screenshots), confidence levels and what remains unknown.

## Where to go next

- **Courses here:** Secure Coding and Application Security (preventing the bugs you found), Security Operations and Incident Response (using your IOCs), Network Security and Monitoring, Operating Systems.
- **Practice:** crackmes.one, picoCTF and other CTF reversing challenges, Flare-On (annual challenge from Mandiant's FLARE team), malware analysis courses with prepared labs.
- **Books:** *Practical Malware Analysis* (Sikorski, Honig), *Practical Binary Analysis* (Andriesse), *The Ghidra Book* (Eagle, Nance), *Reverse Engineering for Beginners* (Dennis Yurichev, free).

## Key terms

- **Triage:** Rapid initial assessment.
- **Calling convention:** Rules for arguments and return values.
- **Decompiler:** A tool producing pseudocode from machine code.
- **IOC:** Indicator of compromise.
- **Packer:** A tool hiding a program until run time.
