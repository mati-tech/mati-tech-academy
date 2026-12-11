---
title: Logs and centralised logging
module: 5
position: 1
minutes: 25
objectives:
  - Find the security-relevant logs on Linux, Windows and network devices
  - Read syslog severity levels and journalctl output
  - Forward logs to a central server
  - Write a small script that finds suspicious logins in a log
skills: [security-monitoring]
sources:
  - title: "RFC 5424: The Syslog Protocol"
    url: https://www.rfc-editor.org/rfc/rfc5424
  - title: "rsyslog documentation"
    url: https://www.rsyslog.com/doc/
  - title: "Microsoft Learn: Audit logon events"
    url: https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/basic-audit-logon-events
---

## Why this matters

When something goes wrong, the first question is "what happened, and when?" Logs answer it, if they exist, are kept long enough, have correct timestamps, and are stored where an attacker can't delete them. Attackers routinely clear local logs, so a central copy is often the only evidence left.

## What to log

- **Authentication:** logins (successful and failed), privilege use (`sudo`), new accounts, password and MFA changes.
- **Network devices:** firewall allows and denies, VPN connections, configuration changes on routers and switches.
- **Servers and applications:** web server access and error logs, database authentication, application audit trails.
- **Security tools:** IDS alerts (lesson 5.2), antivirus/EDR detections, DNS resolver queries.

## Where logs are

**Linux.** Most distributions use systemd's journal, often with rsyslog writing text files too:

```bash
journalctl -u ssh --since "1 hour ago"      # one service ("sshd" on RHEL-family)
journalctl -p warning --since today         # priority warning and worse
journalctl -k | grep nft-drop               # kernel messages, e.g. firewall logs from lesson 2.2
sudo less /var/log/auth.log                 # Debian/Ubuntu authentication log (/var/log/secure on RHEL)
```

**Syslog severities** (RFC 5424) run from 0 to 7: emergency, alert, critical, error, warning, notice, informational, debug. Network devices usually send syslog messages to a server you choose.

**Windows** keeps the Security event log (Event Viewer, or `Get-WinEvent` in PowerShell). Some event IDs every analyst knows:

| Event ID | Meaning |
| --- | --- |
| 4624 | Successful logon (the logon type shows how: 2 interactive, 3 network, 10 remote desktop) |
| 4625 | Failed logon |
| 4672 | Special privileges assigned to a new logon (admin-level logon) |
| 4720 | A user account was created |
| 4732 | A member was added to a security-enabled local group |
| 1102 | The audit log was cleared |

## Centralising logs

Send logs to a **central log server** or SIEM (lesson 5.3) so they survive a compromised host and can be searched together. With rsyslog on each Linux host, add a file such as `/etc/rsyslog.d/90-forward.conf`:

```text
*.* @@logs.example.internal:514
```

`@@` forwards over TCP, `@` over UDP (which can silently lose messages). For production, encrypt the transport with TLS, and restrict who can read and delete the central logs. Agents such as Elastic Agent, Wazuh agent or Fluent Bit do the same with more features. Windows uses Windows Event Forwarding or an agent.

Three essentials:

1. **Time sync (NTP)** on every device. Correlating events across machines is impossible when clocks disagree by minutes. Use UTC in central storage.
2. **Retention:** keep logs long enough for investigations and legal requirements (many incidents are discovered months later). Write the period down in a policy.
3. **Protect integrity:** central storage that sources can write to but not delete from.

Logs often contain personal data (usernames, IP addresses), so data-protection laws apply: collect what you need, protect it, and delete it on schedule.

## Looking for suspicious logins

A short script can find password-guessing and a successful login after failures, a classic sign of a guessed password:

```python
import re
from collections import Counter

failed = Counter()
pattern = re.compile(r"(Failed|Accepted) (\w+) for (?:invalid user )?(\S+) from (\S+)")

with open("auth.log") as log:
    for line in log:
        m = pattern.search(line)
        if not m:
            continue
        result, method, user, ip = m.groups()
        if result == "Failed":
            failed[ip] += 1
        elif ip in failed:
            print(f"ALERT: {user} logged in with {method} from {ip} after {failed[ip]} failure(s)")

for ip, count in failed.most_common():
    print(f"{ip}: {count} failed login(s)")
```

With this sample `auth.log`:

```text
Dec 11 09:14:02 web1 sshd[2211]: Failed password for invalid user admin from 203.0.113.9 port 50122 ssh2
Dec 11 09:14:05 web1 sshd[2211]: Failed password for invalid user test from 203.0.113.9 port 50130 ssh2
Dec 11 09:14:09 web1 sshd[2213]: Failed password for root from 203.0.113.9 port 50144 ssh2
Dec 11 09:20:41 web1 sshd[2301]: Accepted publickey for admin from 10.10.99.5 port 51200 ssh2: ED25519 SHA256:abc
Dec 11 09:31:17 web1 sshd[2350]: Failed password for deploy from 198.51.100.23 port 40001 ssh2
Dec 11 09:31:22 web1 sshd[2350]: Accepted password for deploy from 198.51.100.23 port 40001 ssh2
```

it prints:

```text
ALERT: deploy logged in with password from 198.51.100.23 after 1 failure(s)
203.0.113.9: 3 failed login(s)
198.51.100.23: 1 failed login(s)
```

The `deploy` account accepted a **password** login from an external address right after a failure: that account should use keys only (lesson 2.3), so this deserves investigation. In practice a SIEM runs rules like this continuously.

## Common mistakes

- **Logs only on the local machine**, deleted by the attacker.
- **Clocks out of sync** across devices.
- **Logging everything at debug level** and drowning in noise, or logging nothing useful.
- **No one looks at the logs** until after an incident.

## Try it

1. On your Linux VM, list the last 20 SSH log entries and all `sudo` uses today (`journalctl _COMM=sudo --since today`).
2. Which Windows event IDs would you watch to detect someone creating a new admin account?

Possible answers: 1. Output depends on your VM; each `sudo` entry shows who ran which command. 2. 4720 (account created) followed by 4732 (added to a group such as Administrators), and 4672 when it logs on with admin privileges.

## Summary

- Log authentication, network devices, servers, applications and security tools.
- Use `journalctl` and `/var/log` on Linux, the Security log and key event IDs on Windows.
- Forward logs centrally (rsyslog, agents), sync clocks, set retention and protect integrity.
- Simple rules, like "success after failures", find real problems.

## Key terms

- **Syslog:** A standard for sending log messages, with facilities and severities.
- **journald / journalctl:** systemd's logging service and its query tool.
- **Event ID:** The number identifying a Windows event type.
- **Log retention:** How long logs are kept.
- **NTP:** Network Time Protocol, used to synchronise clocks.
