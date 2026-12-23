---
title: Threat hunting
module: 3
position: 3
minutes: 30
objectives:
  - Form hunting hypotheses
  - Hunt with stack counting and baselines
  - Turn hunts into detections
skills: [security-investigation-forensics, security-monitoring-detection]
sources:
  - title: "Velociraptor: hunting across endpoints"
    url: https://docs.velociraptor.app/
  - title: "THOR/PEAK threat hunting framework (Splunk)"
    url: https://www.splunk.com/en_us/blog/security/peak-threat-hunting-framework.html
---

## Why this matters

Detections only catch what someone thought of in advance. Skilled attackers avoid known signatures and can sit in a network for weeks. **Threat hunting** is proactively searching for attackers that no alert has found, and every successful hunt can become a new detection.

## Hunting starts with a hypothesis

A good hypothesis is specific and testable, drawn from threat intelligence, ATT&CK, recent incidents or new data sources:

- "An attacker is maintaining persistence through scheduled tasks pointing to user-writable folders." (T1053.005)
- "Compromised accounts are being used to log on to servers outside working hours."
- "Something is beaconing to a rare external domain."

Frameworks such as **PEAK** (Prepare, Execute, Act with Knowledge) describe three hunt types: **hypothesis-driven**, **baseline** (find deviations from normal) and **model-assisted** (machine-learning outliers).

## Stack counting: rare is interesting

**Stacking** counts how often each value occurs across the environment. Malware is usually rare: one host, one odd path, one unusual parent. Sorting by the least common values surfaces it:

```python
from collections import Counter

# Scheduled task actions collected from 400 hosts (e.g. with Velociraptor)
tasks = (["C:\\Program Files\\Google\\Update\\GoogleUpdate.exe"] * 390
         + ["C:\\Windows\\System32\\defrag.exe"] * 400
         + ["C:\\Program Files\\Backup\\agent.exe"] * 120
         + ["C:\\Users\\anna\\AppData\\Roaming\\Microsoft\\svc.exe"]
         + ["C:\\ProgramData\\Intel\\igfx_upd.exe"] * 2
         + ["C:\\Program Files (x86)\\Zoom\\bin\\Zoom.exe"] * 35)

counts = Counter(tasks)
print("least common scheduled task actions:")
for path, n in sorted(counts.items(), key=lambda kv: kv[1])[:4]:
    risky = any(p in path for p in ("\\AppData\\", "\\ProgramData\\", "\\Temp\\"))
    print(f"{n:4} host(s)  {path}{'   <- user-writable location, investigate' if risky else ''}")

# Baseline hunt: logons to servers outside 07:00-20:00 by non-service accounts
logons = [("srv-db1", "oleg", 2), ("srv-db1", "svc-backup", 1), ("srv-file", "anna", 14), ("srv-file", "maria", 23), ("srv-db1", "oleg", 3)]
odd = Counter((h, u) for h, u, hour in logons if not 7 <= hour < 20 and not u.startswith("svc-"))
print("\nout-of-hours server logons:", dict(odd))
```

```text
least common scheduled task actions:
   1 host(s)  C:\Users\anna\AppData\Roaming\Microsoft\svc.exe   <- user-writable location, investigate
   2 host(s)  C:\ProgramData\Intel\igfx_upd.exe   <- user-writable location, investigate
  35 host(s)  C:\Program Files (x86)\Zoom\bin\Zoom.exe
 120 host(s)  C:\Program Files\Backup\agent.exe

out-of-hours server logons: {('srv-db1', 'oleg'): 2, ('srv-file', 'maria'): 1}
```

Rare doesn't mean malicious (a single engineer's tool is rare too), but it's where to look first. Every finding is checked: the hash's reputation, the signer, the file's creation time, the user's role.

## Running a hunt

1. **Prepare**: hypothesis, relevant ATT&CK techniques, data needed (and whether you have it), time box.
2. **Execute**: query, stack, visualise, pivot on anything odd.
3. **Act**: if you find an attacker, start incident response. Either way, document what you looked at and found.
4. **Feed back**: turn the query into a scheduled detection if it's precise enough, add missing log sources, and record a baseline for next time.

A hunt that finds nothing still has value: it confirms an area is clean, and often reveals visibility gaps.

## Common mistakes

- **Hunting without a hypothesis**, wandering through dashboards.
- **Hunting where you have no data.**
- **Not documenting**, so the same hunt is repeated blindly.
- **Treating rare as malicious** without checking.
- **Never converting results into detections.**

## Try it

Write a hunting hypothesis and the data you need for "attackers dumping credentials from LSASS".

Possible answer: hypothesis: "A process other than known security tools has opened LSASS with memory-read access in the last 30 days" (T1003.001). Data: Sysmon event 10 (ProcessAccess) with TargetImage `lsass.exe` and GrantedAccess values such as 0x1010 or 0x1fffff, or EDR LSASS access telemetry. Stack the SourceImage values across hosts and investigate the rare ones; also look for `procdump`, `comsvcs.dll MiniDump` command lines and LSASS dump files.

## Summary

- Threat hunting proactively searches for attackers that detections missed, starting from specific hypotheses.
- Stack counting and baselines surface rare and abnormal activity, which you then verify.
- Document every hunt and turn successful queries into detections and new log sources.

## Key terms

- **Threat hunting:** Proactive searching for undetected threats.
- **Hypothesis:** A specific, testable assumption about attacker activity.
- **Stack counting:** Counting value frequencies to find rare items.
- **Baseline:** A record of normal behaviour to compare against.
- **Pivoting:** Following one finding to related data.
