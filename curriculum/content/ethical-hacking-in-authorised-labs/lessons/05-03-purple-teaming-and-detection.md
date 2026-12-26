---
title: Purple teaming and detection
module: 5
position: 3
minutes: 35
objectives:
  - Work with defenders during tests
  - Map tests to MITRE ATT&CK
  - Turn findings into detections
skills: [pentest-reporting]
sources:
  - title: "MITRE ATT&CK"
    url: https://attack.mitre.org/
  - title: "Atomic Red Team (Red Canary)"
    url: https://github.com/redcanaryco/atomic-red-team
  - title: "Sigma: generic signature format for SIEM systems"
    url: https://github.com/SigmaHQ/sigma
---

## Why this matters

A penetration test that ends with "we got in" and a list of patches misses half the value. Attackers will eventually find a way in, so organisations also need to **detect** them quickly. In **purple teaming**, testers (red) and defenders (blue) work side by side: the red team runs a technique, the blue team checks whether it was logged, alerted and investigated, and together they fix the gaps. It turns each test into lasting improvements in detection.

## How a purple team exercise runs

1. **Choose techniques** relevant to the threats the organisation faces, using MITRE ATT&CK (for example the techniques used by ransomware groups in the sector).
2. **Run each technique** in a controlled way (manually or with frameworks such as Atomic Red Team, MITRE Caldera), recording exact times and hosts.
3. **Check telemetry**: was it logged (EDR, Sysmon, Windows event logs, cloud logs)? Was there an alert? Did an analyst see and understand it?
4. **Fix and retest**: add missing logging, write or tune a detection rule, rerun the technique until detected.
5. **Track coverage** over time.

## Measuring detection coverage

The example records the outcome of an exercise per ATT&CK technique and summarises where the gaps are:

```python
from collections import Counter
results = [  # (technique ID, name, logged?, alerted?, time to detect in minutes or None)
    ("T1566.001", "Spearphishing attachment", True, True, 4),
    ("T1059.001", "PowerShell", True, True, 2),
    ("T1003.001", "LSASS memory dumping", True, True, 1),
    ("T1558.003", "Kerberoasting", True, False, None),
    ("T1021.002", "SMB/admin shares lateral movement", True, False, None),
    ("T1053.005", "Scheduled task persistence", True, True, 35),
    ("T1048", "Exfiltration over alternative protocol (DNS)", False, False, None),
    ("T1562.001", "Disable or modify security tools", True, True, 3),
]
status = Counter("detected" if a else "logged only" if l else "not logged" for _, _, l, a, _ in results)
print("coverage:", dict(status), f"-> {status['detected'] / len(results):.0%} detected")
for tid, name, logged, alerted, ttd in results:
    if not alerted:
        need = "add a detection rule" if logged else "enable logging first, then a rule"
        print(f"  gap {tid:10} {name:46} {need}")
slow = [(tid, ttd) for tid, _, _, a, ttd in results if a and ttd > 15]
print("slow detections:", slow)
```

```text
coverage: {'detected': 5, 'logged only': 2, 'not logged': 1} -> 62% detected
  gap T1558.003  Kerberoasting                                  add a detection rule
  gap T1021.002  SMB/admin shares lateral movement              add a detection rule
  gap T1048      Exfiltration over alternative protocol (DNS)   enable logging first, then a rule
slow detections: [('T1053.005', 35)]
```

Five of eight techniques raised alerts. Kerberoasting and lateral movement over admin shares were logged but not alerted (events 4769 and 5140 exist; rules are needed), DNS exfiltration wasn't logged at all (DNS query logging is missing), and the scheduled-task alert took 35 minutes to reach an analyst. That's a concrete improvement plan, mapped to ATT&CK so progress can be tracked.

## Turning a finding into a detection

Detection rules can be written in **Sigma**, a vendor-neutral format converted into Splunk, Elastic, Sentinel or other SIEM queries. A simplified Sigma rule for the Kerberoasting gap:

```text
title: Possible Kerberoasting (RC4 service ticket requests)
logsource: { product: windows, service: security }
detection:
  selection:
    EventID: 4769
    TicketEncryptionType: '0x17'        # RC4, typical of roasting tools
  filter_machine_accounts:
    ServiceName|endswith: '$'
  condition: selection and not filter_machine_accounts
level: medium
```

Test the rule by rerunning the technique in the lab or with the client, and tune it to reduce false positives (some legacy systems still request RC4 tickets legitimately).

## Common mistakes

- **Red and blue working in silos**, so nothing changes after the test.
- **Testing techniques irrelevant** to the organisation's threats.
- **Counting "logged" as "detected".**
- **Rules never retested** after tuning.
- **No record of exact times**, so defenders can't find the test activity.

## Try it

Your test used password spraying against the VPN at 02:00 and nobody noticed. Propose a detection and how you'd verify it.

Possible answer: detection: alert when one source IP has failed logons for many (for example more than 10) distinct accounts within 10 minutes, or when many accounts each have one or two failures from IPs outside the usual countries; sources: VPN authentication logs or the identity provider's sign-in logs sent to the SIEM. Verify by rerunning a controlled spray with agreed test accounts and checking the alert fires and reaches the on-call analyst, then tune thresholds against a week of normal traffic.

## Summary

- Purple teaming pairs testers and defenders to check logging, alerting and response for each technique.
- MITRE ATT&CK gives a common language for choosing techniques and tracking detection coverage.
- Turn gaps into logging changes and rules (for example in Sigma), then retest until detected.

## Key terms

- **Purple team:** Red and blue teams working together.
- **MITRE ATT&CK:** A knowledge base of attacker tactics and techniques.
- **Detection coverage:** The share of relevant techniques that raise alerts.
- **Sigma:** A generic format for SIEM detection rules.
- **Atomic Red Team:** A library of small tests for ATT&CK techniques.
