---
title: Endpoint protection and EDR
module: 4
position: 2
minutes: 35
objectives:
  - Configure antivirus, firewall and attack surface reduction
  - Explain EDR and how it helps responders
  - Respond to endpoint alerts
skills: [endpoint-security-compliance]
sources:
  - title: "Microsoft Learn: Attack surface reduction rules reference"
    url: https://learn.microsoft.com/en-us/defender-endpoint/attack-surface-reduction-rules-reference
  - title: "MITRE ATT&CK for Enterprise"
    url: https://attack.mitre.org/
  - title: "NIST SP 800-61 Rev. 3: Incident response recommendations"
    url: https://csrc.nist.gov/pubs/sp/800/61/r3/final
---

## Why this matters

Even well-patched, hardened devices get attacked: phishing attachments, malicious browser downloads, stolen credentials, living-off-the-land techniques that abuse built-in tools like PowerShell. **Endpoint protection** blocks known threats; **EDR** (endpoint detection and response) records what happens on devices so analysts can spot and stop attacks that get through. The endpoint team deploys, configures and keeps these tools healthy; security operations uses them.

## Layers of protection

- **Next-generation antivirus (NGAV)**: signatures plus behaviour and machine-learning detection, cloud lookups, **tamper protection** (attackers and users can't switch it off).
- **Attack surface reduction (ASR) rules**: block common techniques, such as Office apps creating child processes, executable content from email, credential stealing from LSASS, obfuscated scripts, and untrusted USB executables. Roll out in **audit mode** first, review hits, then enforce with exclusions where justified.
- **Network protection and web filtering**: block known malicious domains.
- **Controlled folder access**: ransomware protection for key folders.
- **Application control**: allow only trusted software (strongest, most effort).
- **Host firewall** with central policy.

Products include Microsoft Defender for Endpoint, CrowdStrike Falcon, SentinelOne, Sophos, ESET, and in Russia Kaspersky Endpoint Security / EDR and Positive Technologies products, among others.

## What EDR adds

EDR agents record **telemetry** (process starts with command lines and parents, file and registry changes, network connections, logons, script content) and detect suspicious **behaviour chains**, mapped to MITRE ATT&CK techniques. Responders can **isolate** a device from the network (keeping the EDR connection), kill processes, quarantine files, collect investigation packages and search across the fleet ("which devices ran this hash?").

A simplified detection on process telemetry: Office spawning a script interpreter that downloads something, a classic phishing pattern (ATT&CK T1566 phishing → T1059 command and scripting interpreter):

```python
events = [
    {"t": "09:14:02", "host": "PC-0331", "pid": 4120, "ppid": 812,  "image": "OUTLOOK.EXE",  "cmd": "outlook.exe"},
    {"t": "09:14:40", "host": "PC-0331", "pid": 5544, "ppid": 4120, "image": "WINWORD.EXE",  "cmd": "winword.exe /n C:\\Users\\olga\\AppData\\Local\\Temp\\Invoice_4471.docm"},
    {"t": "09:14:47", "host": "PC-0331", "pid": 6012, "ppid": 5544, "image": "powershell.exe", "cmd": "powershell -nop -w hidden -enc SQBFAFgAIAAoAE4AZQB3AC0ATwBiAGoAZQBjAHQA..."},
    {"t": "09:14:49", "host": "PC-0331", "pid": 6012, "ppid": 5544, "image": "powershell.exe", "net": "203.0.113.77:443"},
    {"t": "10:02:11", "host": "PC-0118", "pid": 7001, "ppid": 650,  "image": "powershell.exe", "cmd": "powershell -File C:\\IT\\Scripts\\Detect-TempSize.ps1"},
]
office = {"WINWORD.EXE", "EXCEL.EXE", "POWERPNT.EXE", "OUTLOOK.EXE"}
interpreters = {"powershell.exe", "cmd.exe", "wscript.exe", "cscript.exe", "mshta.exe", "rundll32.exe"}
by_pid = {(e["host"], e["pid"]): e for e in events if "cmd" in e}

for e in events:
    if "cmd" not in e or e["image"] not in interpreters: continue
    parent = by_pid.get((e["host"], e["ppid"]))
    reasons = []
    if parent and parent["image"] in office: reasons.append(f"spawned by {parent['image']} (ATT&CK T1059 via T1566)")
    if " -enc" in e["cmd"] or "-encodedcommand" in e["cmd"].lower(): reasons.append("encoded command line")
    if "-w hidden" in e["cmd"]: reasons.append("hidden window")
    conns = [x["net"] for x in events if x.get("net") and x["host"] == e["host"] and x["pid"] == e["pid"]]
    if conns: reasons.append(f"network connection to {', '.join(conns)}")
    severity = "HIGH" if len(reasons) >= 3 else ("low" if reasons else "none")
    print(f"{e['t']} {e['host']} {e['image']}: {severity}" + "".join(f"\n    - {r}" for r in reasons))
```

```text
09:14:47 PC-0331 powershell.exe: HIGH
    - spawned by WINWORD.EXE (ATT&CK T1059 via T1566)
    - encoded command line
    - hidden window
    - network connection to 203.0.113.77:443
10:02:11 PC-0118 powershell.exe: none
```

The IT script on PC-0118 isn't flagged; the phishing chain on PC-0331 is. Real EDR combines many such signals with reputation and machine learning, but the principle (behaviour in context, not just file signatures) is the same. The ASR rule "Block all Office applications from creating child processes" would have stopped this chain before it started.

## Responding to an endpoint alert

1. **Triage**: is it a true positive? Look at the process tree, user, file reputation, network destinations.
2. **Contain**: isolate the device if active compromise is likely; disable or reset the user's credentials and revoke sessions if they may be stolen.
3. **Investigate**: scope across the fleet (same hash, domain, technique), timeline, persistence mechanisms.
4. **Eradicate and recover**: remove malware, or wipe and re-provision (often faster and safer with Autopilot); restore data.
5. **Learn**: which control could have prevented it (ASR rule, macro policy, patch)? Implement it.

## The endpoint team's role

- Deploy agents to **every** device (reconcile with inventory, lesson 1.2), keep them updated and healthy (sensor reporting, definitions current).
- Configure policies (ASR, exclusions, tamper protection) with security operations.
- Manage **exclusions** carefully: every exclusion is a blind spot; scope them narrowly (specific paths and processes, not whole drives).
- Support responders: isolation, re-provisioning, collecting data.

## Common mistakes

- **Devices without the agent** or with a broken sensor nobody notices.
- **Broad exclusions** added to fix performance problems.
- **Enforcing ASR rules without audit**, breaking business macros, then disabling them all.
- **Tamper protection off**, so attackers disable the agent.
- **Cleaning instead of re-imaging** after serious compromise.

## Try it

EDR raises an alert: `excel.exe` started `rundll32.exe` loading a DLL from the user's Downloads folder, followed by a connection to an unknown IP. What do you do?

Possible answer: treat as likely true positive: isolate the device via EDR, check the process tree, file hash reputation and the IP; identify the source (an email attachment?) and search the fleet and mail system for the same file or sender; reset the user's password and revoke sessions; collect an investigation package, then re-provision the device; enable or enforce the ASR rule blocking Office child processes and macros from the internet if not already in place.

## Summary

- Endpoint protection layers NGAV, ASR rules, network protection, application control and firewalls; roll out ASR in audit first.
- EDR records behaviour, detects suspicious chains mapped to ATT&CK, and lets responders isolate, investigate and remediate.
- The endpoint team ensures full coverage and health, narrow exclusions, tamper protection, and supports responders.

## Key terms

- **NGAV:** Next-generation antivirus.
- **EDR:** Endpoint detection and response.
- **ASR rules:** Attack surface reduction rules blocking common techniques.
- **Process tree:** Parent–child relationships between processes.
- **Device isolation:** Cutting a device off the network except for the security tool.
- **Exclusion:** A path or process the security tool doesn't scan.
