---
title: Logs and log analysis
module: 5
position: 2
minutes: 35
objectives:
  - Use syslog and journald
  - Centralise logs
  - Find problems in logs
skills: [network-service-operations, network-troubleshooting]
sources:
  - title: "RFC 5424: The Syslog Protocol"
    url: https://www.rfc-editor.org/rfc/rfc5424
  - title: "man7.org: journalctl(1)"
    url: https://man7.org/linux/man-pages/man1/journalctl.1.html
  - title: "nginx: configuring logging"
    url: https://nginx.org/en/docs/http/ngx_http_log_module.html
---

## Why this matters

Monitoring tells you something is wrong; logs usually tell you **what** and **why**. They're also your record for security investigations and audits. But logs scattered across fifty servers, in different formats and time zones, with no retention policy, are almost useless when you need them most, in the middle of an incident or months later during an investigation.

## Where logs come from

- **syslog** (RFC 5424): network devices, firewalls, appliances and Linux services send messages with a **facility** (kern, auth, daemon, local0–7) and **severity** (0 emerg … 3 err, 4 warning, 6 info, 7 debug) over UDP/TCP 514 or TLS 6514.
- **journald** on systemd Linux: `journalctl -u nginx --since "10 min ago"`, `journalctl -p err -b`, `journalctl -f` (follow), `-o json` for structured output.
- **Application logs**: nginx access and error logs, Postfix mail logs, DHCP/DNS server logs, VPN logs.
- **Windows Event Logs**: System, Security, Application and service-specific channels; forward with Windows Event Forwarding or agents.

## Centralising

Ship logs to a central system: rsyslog/syslog-ng relays, agents (Fluent Bit, Vector, Elastic Agent, Promtail/Alloy), into Elasticsearch/OpenSearch, Grafana Loki, Graylog, Splunk, or a SIEM (in Russia, products such as MaxPatrol SIEM or KUMA are common). Essentials:

- **Synchronised time** (lesson 2.3) and timestamps with time zones (preferably UTC).
- **Structured fields** (JSON) where possible, so you can filter by status, host, user.
- **Retention** by type and regulation (security logs often 1 year or more), with protection against tampering.
- **Privacy**: logs contain IP addresses, usernames and sometimes personal data; restrict access and don't log secrets or full request bodies.

## Finding problems

Start from the time and the symptom, then filter, count and compare. A short analysis of nginx access logs with upstream fields (lesson 3.1):

```python
import re
from collections import Counter, defaultdict

log = """\
10.20.5.17 - - [23/Dec/2026:10:14:01 +0300] "GET /crm/ HTTP/1.1" 200 5120 "-" "Mozilla/5.0" upstream=10.20.10.11:8080 rt=0.082
10.20.5.18 - - [23/Dec/2026:10:14:02 +0300] "GET /crm/api/deals HTTP/1.1" 502 157 "-" "Mozilla/5.0" upstream=10.20.10.12:8080 rt=0.001
10.20.6.40 - - [23/Dec/2026:10:14:02 +0300] "POST /crm/api/deals HTTP/1.1" 200 640 "-" "Mozilla/5.0" upstream=10.20.10.11:8080 rt=0.230
10.20.5.17 - - [23/Dec/2026:10:14:03 +0300] "GET /crm/api/tasks HTTP/1.1" 502 157 "-" "Mozilla/5.0" upstream=10.20.10.12:8080 rt=0.000
10.20.7.12 - - [23/Dec/2026:10:14:05 +0300] "GET /crm/reports/annual HTTP/1.1" 504 167 "-" "Mozilla/5.0" upstream=10.20.10.11:8080 rt=60.001
10.20.5.19 - - [23/Dec/2026:10:14:06 +0300] "GET /crm/api/deals HTTP/1.1" 200 2048 "-" "Mozilla/5.0" upstream=10.20.10.11:8080 rt=0.095
203.0.113.200 - - [23/Dec/2026:10:14:06 +0300] "GET /wp-login.php HTTP/1.1" 404 153 "-" "curl/8.5" upstream=- rt=0.000
203.0.113.200 - - [23/Dec/2026:10:14:06 +0300] "GET /.env HTTP/1.1" 404 153 "-" "curl/8.5" upstream=- rt=0.000
10.20.5.21 - - [23/Dec/2026:10:14:07 +0300] "GET /crm/api/tasks HTTP/1.1" 502 157 "-" "Mozilla/5.0" upstream=10.20.10.12:8080 rt=0.001
10.20.6.41 - - [23/Dec/2026:10:14:08 +0300] "GET /crm/ HTTP/1.1" 200 5120 "-" "Mozilla/5.0" upstream=10.20.10.11:8080 rt=0.079
"""
line = re.compile(r'(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] "(?P<method>\S+) (?P<path>\S+) \S+" (?P<status>\d{3}) \d+ "[^"]*" "(?P<ua>[^"]*)" upstream=(?P<up>\S+) rt=(?P<rt>[\d.]+)')
rows = [m.groupdict() for m in map(line.match, log.splitlines()) if m]

print("status codes:", dict(Counter(r["status"] for r in rows)))
by_up = defaultdict(Counter)
for r in rows:
    by_up[r["up"]][r["status"][0] + "xx"] += 1
for up, c in sorted(by_up.items()):
    print(f"upstream {up:18} {dict(c)}")
slow = [r for r in rows if float(r["rt"]) > 5]
print("slow requests:", [(r["path"], r["rt"]) for r in slow])
scanners = Counter(r["ip"] for r in rows if r["status"] == "404" and r["path"] in ("/wp-login.php", "/.env"))
print("probing for common vulnerabilities:", dict(scanners))
```

```text
status codes: {'200': 4, '502': 3, '504': 1, '404': 2}
upstream -                  {'4xx': 2}
upstream 10.20.10.11:8080   {'2xx': 4, '5xx': 1}
upstream 10.20.10.12:8080   {'5xx': 3}
slow requests: [('/crm/reports/annual', '60.001')]
probing for common vulnerabilities: {'203.0.113.200': 2}
```

Three findings in ten lines: every 502 comes from upstream 10.20.10.12 (a broken back end), the annual report times out after 60 s (a slow query hitting `proxy_read_timeout`), and an external address is scanning for WordPress and `.env` files (routine internet noise, but worth blocking or feeding to the SIEM). At scale, the same questions are queries in your log platform: count by status and upstream, top slow paths, top client IPs for 4xx.

## Useful habits

- **Correlate by time** across systems (proxy, app, database, firewall) during an incident.
- Use **request IDs** passed through all layers (`X-Request-ID`) to follow one request.
- Know your **normal**: baseline error rates and log volumes, so anomalies stand out.
- Save the queries that solved incidents into runbooks and dashboards.

## Common mistakes

- **Logs only on the servers themselves** (lost when the server dies or is compromised).
- **Clock skew** between systems, making timelines wrong.
- **Debug logging left on**, filling disks and leaking data.
- **Unparsed text only**, making analysis slow.
- **No retention policy**, either deleting too soon or keeping personal data forever.

## Try it

A user says "the VPN kicked me out at about 14:20 yesterday". How do you investigate with logs?

Possible answer: find the user's sessions in the VPN gateway logs around 14:00–14:40 (by username and client IP): look for the disconnect reason (idle timeout, re-authentication/MFA failure, rekey failure, administrator action, client roaming to a new IP); correlate with the identity provider's sign-in logs (MFA prompts or failures), the firewall logs, and the gateway's system log (restart, failover, licence limit). Check whether other users disconnected at the same time (a gateway event) or only this user (client side or account). Record the answer and, if it's a configuration issue (for example short idle timeouts), raise a change.

## Summary

- Logs come from syslog, journald, application logs and Windows Event Logs; know severity levels and the basic commands.
- Centralise logs with synchronised UTC time, structured fields, retention, tamper protection and access control.
- Analyse by time and symptom: filter, count, group and compare (status by upstream, slow requests, unusual clients); use request IDs and baselines.

## Key terms

- **Syslog:** A standard protocol and format for log messages.
- **Severity / facility:** Importance level / source category of a syslog message.
- **journald:** systemd's logging service.
- **SIEM:** Security information and event management system.
- **Request ID:** An identifier following one request through all systems.
- **Retention:** How long logs are kept.
