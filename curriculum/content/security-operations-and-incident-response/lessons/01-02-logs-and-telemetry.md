---
title: Logs and telemetry
module: 1
position: 2
minutes: 30
objectives:
  - Identify key log sources for security
  - Explain Windows event IDs, Sysmon, Linux and cloud logs
  - Plan log retention and time synchronisation
skills: [security-monitoring-detection]
sources:
  - title: "Microsoft: Sysmon"
    url: https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon
  - title: "NIST SP 800-92: Guide to Computer Security Log Management"
    url: https://csrc.nist.gov/pubs/sp/800/92/final
  - title: "Microsoft: Audit policy recommendations"
    url: https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/audit-policy-recommendations
---

## Why this matters

You can't detect what you don't log. In many incident reports, the investigation stalls because logs were never enabled, were overwritten after a day, or had wrong timestamps. Knowing which logs matter, and what the key events look like, is the foundation of every SOC skill.

## The most valuable sources

| Source | What it shows |
|---|---|
| **Identity** (AD domain controllers, Entra ID, Okta) | Logons, failures, MFA, privilege changes |
| **Endpoints** (Windows event logs, Sysmon, EDR, Linux auditd) | Processes, services, scheduled tasks, file and registry changes |
| **Network** (firewall, proxy, DNS, VPN, NetFlow, IDS) | Connections, domains, blocked traffic, exfiltration |
| **Email** | Phishing, forwarding rules, attachments |
| **Cloud** (AWS CloudTrail, Azure activity logs, Microsoft 365 audit) | API calls, admin actions, data access |
| **Applications and web servers** | Logins, errors, attacks against the app |

## Windows events every analyst knows

| Event ID | Meaning |
|---|---|
| 4624 / 4625 | Successful / failed logon (check the **logon type**: 2 interactive, 3 network, 10 remote desktop) |
| 4672 | Special privileges assigned (admin logon) |
| 4688 | New process created (enable command-line logging) |
| 4720 / 4728 / 4732 | User created / added to a global / local security group |
| 4698 | Scheduled task created |
| 7045 | New service installed |
| 1102 | Security log cleared |
| 4104 | PowerShell script block logged |

**Sysmon** (free, from Microsoft Sysinternals) adds rich events: process creation with hashes and parent processes (event 1), network connections (3), driver loads (6), process access such as LSASS reads (10), file creation (11), registry changes (12–14) and DNS queries (22). With a good configuration (for example SwiftOnSecurity's or Olaf Hartong's), it's one of the best free data sources.

On **Linux**: `/var/log/auth.log` or `secure` (SSH, sudo), `journald`, **auditd** rules for exec and file access, and shell history (unreliable).

## Parsing logs

Logs arrive in many formats; SIEMs **parse** them into fields. A small example with Linux SSH logs:

```python
import re
from collections import Counter

lines = """Dec 22 03:10:01 web1 sshd[811]: Failed password for root from 203.0.113.50 port 52144 ssh2
Dec 22 03:10:03 web1 sshd[811]: Failed password for invalid user admin from 203.0.113.50 port 52150 ssh2
Dec 22 03:10:05 web1 sshd[812]: Failed password for root from 203.0.113.50 port 52158 ssh2
Dec 22 03:11:40 web1 sshd[820]: Accepted publickey for deploy from 10.0.0.12 port 40122 ssh2
Dec 22 03:12:02 web1 sudo:   deploy : TTY=pts/0 ; PWD=/home/deploy ; USER=root ; COMMAND=/usr/bin/systemctl restart nginx
Dec 22 03:15:19 web1 sshd[901]: Accepted password for root from 203.0.113.50 port 53001 ssh2""".splitlines()

pattern = re.compile(r"(?P<time>\w+ \d+ [\d:]+) (?P<host>\S+) sshd\[\d+\]: (?P<result>Failed|Accepted) (?P<method>\S+) for (invalid user )?(?P<user>\S+) from (?P<ip>\S+)")
events = [m.groupdict() for line in lines if (m := pattern.search(line))]
for e in events:
    print(f"{e['time']}  {e['result']:8} {e['method']:9} user={e['user']:7} ip={e['ip']}")

fails = Counter(e["ip"] for e in events if e["result"] == "Failed")
for e in events:
    if e["result"] == "Accepted" and fails[e["ip"]] >= 3:
        print(f"ALERT: {e['ip']} logged in as {e['user']} after {fails[e['ip']]} failures (possible brute force success)")
```

```text
Dec 22 03:10:01  Failed   password  user=root    ip=203.0.113.50
Dec 22 03:10:03  Failed   password  user=admin   ip=203.0.113.50
Dec 22 03:10:05  Failed   password  user=root    ip=203.0.113.50
Dec 22 03:11:40  Accepted publickey user=deploy  ip=10.0.0.12
Dec 22 03:15:19  Accepted password  user=root    ip=203.0.113.50
ALERT: 203.0.113.50 logged in as root after 3 failures (possible brute force success)
```

## Time, retention and integrity

- **Time synchronisation**: all systems on NTP, logs in UTC or with time zones, or timelines become impossible to build.
- **Retention**: keep enough to investigate incidents discovered late (often 90 days searchable and a year or more archived); regulations may require more.
- **Integrity**: forward logs off the host quickly, because attackers clear local logs (event 1102).
- **Volume and cost**: filter noise at the source rather than skipping whole sources.

## Common mistakes

- **Process command lines and PowerShell logging not enabled.**
- **Default log sizes**, overwritten within hours on busy servers.
- **No DNS or proxy logs**, hiding command-and-control traffic.
- **Unsynchronised clocks.**
- **Logging only on servers**, not workstations where attacks usually start.

## Try it

A domain controller shows event 4625 thousands of times for many accounts from one workstation, then a 4624 logon type 3 for `svc-backup` followed by 4672. What happened?

Possible answer: password spraying from that workstation (many failures across accounts), then a successful network logon to a service account that has admin privileges (4672). Investigate the source workstation, reset the service account, and check what it did next.

## Summary

- Identity, endpoint, network, email, cloud and application logs are the core sources.
- Know key Windows events (4624/4625, 4688, 4720, 4698, 7045, 1102, 4104) and Sysmon's richer telemetry.
- Parse logs into fields, keep clocks in sync, retain logs long enough and forward them off hosts.

## Key terms

- **Telemetry:** Data emitted by systems about their activity.
- **Event ID:** A number identifying a Windows event type.
- **Sysmon:** A free Windows tool logging detailed system activity.
- **Logon type:** The way a Windows logon happened (interactive, network, RDP…).
- **Log retention:** How long logs are kept.
- **Parsing:** Extracting fields from raw log text.
