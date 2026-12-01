---
title: Logging and monitoring
module: 3
position: 4
minutes: 35
objectives:
  - Explain why logs matter for detection, investigation and accountability
  - Decide which security events to log, and which data must never be logged
  - Find and read authentication logs on Linux
  - Write a simple script that spots brute-force attempts, and describe how SIEMs and alerts work
skills: [system-network-defense]
sources:
  - title: "OWASP Logging Cheat Sheet"
    url: https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html
  - title: "NIST SP 800-92: Guide to Computer Security Log Management"
    url: https://csrc.nist.gov/pubs/sp/800/92/final
  - title: "systemd documentation: journalctl"
    url: https://www.freedesktop.org/software/systemd/man/latest/journalctl.html
---

## Why this matters

Prevention eventually fails: a password is phished, a patch is late. What decides the damage then is how quickly you **notice**. Attackers who go unnoticed for weeks can steal everything; attackers spotted in minutes can be locked out. Logs are how you notice, and how you later answer "what happened, when, and who did it?" "Security logging and alerting failures" is a category of the OWASP Top 10 for this reason.

## What logs are for

| Purpose | Example |
| --- | --- |
| **Detection** | Hundreds of failed logins from one address in a minute |
| **Investigation** | After a breach: which account was used, from where, and what it accessed |
| **Accountability** | Who changed the price of a product, and when (the AAA from lesson 1.2) |
| **Troubleshooting** | Why a service stopped |

## What to log

The OWASP Logging Cheat Sheet recommends always logging, among others:

- **authentication successes and failures**;
- **authorisation failures** (someone tried something they're not allowed to do);
- input validation failures (unexpected or malformed input);
- application errors and system events (startup, shutdown, configuration changes);
- **high-risk actions**: creating users, changing permissions, deleting data, exporting data.

Each log entry should answer **when** (an accurate timestamp, with clocks synchronised by NTP), **where** (which system or application), **who** (user, IP address) and **what** (the action and its result).

### What never to log

Logs are read by many people and kept for a long time, so they must not become a leak themselves. Don't log:

- passwords (even wrong ones: a wrong password is often a typo of the right one);
- session identifiers and access tokens;
- encryption keys, database connection strings and other secrets;
- card numbers, government ID numbers and sensitive personal data such as health information.

Mask or remove these before writing a log line, and make sure the law allows the monitoring you do.

## Authentication logs on Linux

On Ubuntu and Debian, SSH logins appear in `/var/log/auth.log` and in the systemd journal:

```bash
sudo tail -n 20 /var/log/auth.log
sudo grep "Failed password" /var/log/auth.log | tail -n 5
journalctl -u ssh --since today
journalctl -u ssh -p warning --since "1 hour ago"
last -n 10
```

(`last` shows recent successful logins.) Put any Linux server on the internet with password login turned on, and within hours you'll see lines like these:

```text
Dec  1 02:10:01 web sshd[811]: Failed password for root from 203.0.113.50 port 50122 ssh2
Dec  1 02:10:05 web sshd[813]: Failed password for invalid user admin from 203.0.113.50 port 50130 ssh2
Dec  1 06:45:12 web sshd[902]: Accepted publickey for anna from 198.51.100.7 port 51022 ssh2
```

That's the automated guessing from lesson 1.1, and why the Linux course switched SSH to keys only.

## Spotting patterns with a script

Reading logs by eye doesn't scale. Here's a small Python script that counts failed logins per address, flags likely brute force, and highlights the most worrying pattern: a **successful login after failures** from the same address.

```python
import re
from collections import Counter

log = """\
Dec  1 02:10:01 web sshd[811]: Failed password for root from 203.0.113.50 port 50122 ssh2
Dec  1 02:10:03 web sshd[811]: Failed password for root from 203.0.113.50 port 50124 ssh2
Dec  1 02:10:05 web sshd[813]: Failed password for invalid user admin from 203.0.113.50 port 50130 ssh2
Dec  1 02:10:07 web sshd[813]: Failed password for invalid user test from 203.0.113.50 port 50131 ssh2
Dec  1 02:10:09 web sshd[815]: Failed password for invalid user oracle from 203.0.113.50 port 50140 ssh2
Dec  1 02:10:11 web sshd[815]: Failed password for root from 203.0.113.50 port 50142 ssh2
Dec  1 06:45:12 web sshd[902]: Accepted publickey for anna from 198.51.100.7 port 51022 ssh2
Dec  1 07:02:30 web sshd[950]: Failed password for ben from 192.0.2.44 port 40001 ssh2
Dec  1 07:02:41 web sshd[950]: Failed password for ben from 192.0.2.44 port 40003 ssh2
Dec  1 07:02:55 web sshd[951]: Accepted password for ben from 192.0.2.44 port 40007 ssh2
"""

failed = re.compile(r"Failed password for (?:invalid user )?(\S+) from (\S+)")
accepted = re.compile(r"Accepted \S+ for (\S+) from (\S+)")

failures = Counter()
for line in log.splitlines():
    if m := failed.search(line):
        user, ip = m.groups()
        failures[ip] += 1
    elif m := accepted.search(line):
        user, ip = m.groups()
        if failures[ip]:
            print(f"CHECK: {user} logged in from {ip} after {failures[ip]} failures")

for ip, count in failures.most_common():
    flag = "  <-- likely brute force" if count >= 5 else ""
    print(f"{ip}: {count} failed logins{flag}")
```

```text
CHECK: ben logged in from 192.0.2.44 after 2 failures
203.0.113.50: 6 failed logins  <-- likely brute force
192.0.2.44: 2 failed logins
```

(`if m := failed.search(line):` searches the line, stores the match in `m` and checks it in one step.) Ben may simply have mistyped his password twice, but "failures, then success" is also what a successful guess looks like, so it deserves a look. To run it on a real server, replace the sample text with `open("/var/log/auth.log").read()` (reading it needs `sudo`).

## From logs to monitoring

One server's log file is a start. Organisations go further:

- **Centralise** logs from all systems in one place, so an attacker who breaks into a server can't simply delete its logs, and events from different systems can be connected.
- A **SIEM** (security information and event management) system collects logs, searches them and applies **detection rules** such as "more than 10 failed logins for one account in 5 minutes" or "admin login from a new country".
- **Alerts** go to people who act on them: a security operations centre (SOC) in larger organisations, the on-call administrator in smaller ones.
- **Tune** the rules: too many false alarms and people stop reading them ("alert fatigue"); too few and attacks slip through.
- **Retain** logs long enough to investigate (often months), and protect them from changes.

Tools like **fail2ban** do a small version of this on one Linux server: they watch the logs and automatically block addresses with too many failures.

## Try it

1. On a Linux VM, look at `/var/log/auth.log` (or `journalctl -u ssh`). Log in once with a wrong password and once correctly; find both entries.
2. Run the script. Add three log lines of your own so that a second address is flagged as brute force.
3. Extend the script to also count failures per **user name**. Which names do attackers try most often in the sample?
4. Your web app logs `login failed for anna@example.com with password Anna2026!`. What's wrong, and what should the line look like?
5. Write two SIEM detection rules, in plain language, for the homework site from lesson 1.3.

## Summary

- Logs support detection, investigation, accountability and troubleshooting.
- Log authentication and authorisation events, input failures, errors and high-risk actions, with when, where, who and what.
- Never log passwords, tokens, keys or sensitive personal data.
- On Linux, SSH events are in `/var/log/auth.log` and `journalctl -u ssh`; simple scripts can spot brute force.
- Centralised logs, SIEM rules and well-tuned alerts turn logs into monitoring.

## Key terms

- **Log:** A record of events produced by a system or application.
- **SIEM:** A system that collects, searches and correlates logs and raises alerts.
- **Detection rule:** A condition in logs that should trigger an alert.
- **Alert fatigue:** When too many false alarms make people ignore alerts.
- **SOC:** A security operations centre, the team that monitors and responds to alerts.
