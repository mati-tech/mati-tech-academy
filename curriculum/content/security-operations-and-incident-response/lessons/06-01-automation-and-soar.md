---
title: Automation and SOAR
module: 6
position: 1
minutes: 30
objectives:
  - Automate enrichment and response
  - Design safe automated playbooks
  - Use scripts and APIs in the SOC
skills: [incident-response-handling, security-monitoring-detection]
sources:
  - title: "Shuffle: open-source SOAR"
    url: https://shuffler.io/docs
  - title: "Microsoft Sentinel: automation with playbooks"
    url: https://learn.microsoft.com/en-us/azure/sentinel/automation/automate-responses-with-playbooks
  - title: "TheHive project"
    url: https://docs.strangebee.com/
---

## Why this matters

Analysts spend much of their time on repetitive steps: looking up an IP, checking a hash, finding the user's manager, opening a ticket. Automating those steps lets people spend their time on judgement, cuts response from hours to minutes, and makes handling consistent. Done carelessly, automation can also lock out the CEO at midnight.

## SOAR

**Security orchestration, automation and response** platforms (Splunk SOAR, Microsoft Sentinel playbooks with Logic Apps, Cortex XSOAR, Tines, open-source **Shuffle** with **TheHive** for cases) connect tools through APIs and run **playbooks**: workflows triggered by alerts.

Typical automated steps:

- **Enrichment**: reputation lookups, geolocation, asset and user details, related alerts.
- **Case management**: create and update tickets, assign by severity.
- **Notification**: message the on-call analyst, ask the user "Did you just log in from Brazil?".
- **Response**: isolate a host, disable an account, block an IP or domain, purge an email.

## Safe automation

Not every action should be automatic. A useful rule: **automate reversible, low-impact actions fully; require human approval for disruptive ones**.

| Action | Automate? |
|---|---|
| Enrich, open ticket, notify | Always |
| Purge a confirmed phishing email | Yes |
| Block a domain from a high-confidence feed | Yes, with an allow list for critical domains |
| Isolate a workstation on a high-confidence ransomware detection | Often yes |
| Disable an executive's or a service account | Human approval |
| Isolate a production server | Human approval |

Build in **guardrails**: allow lists (never isolate the domain controllers automatically), rate limits (no more than N isolations per hour without a human), logging of every action, and an easy undo.

```python
import json

ALLOW_NEVER_ISOLATE = {"dc01", "dc02", "erp-db"}
MAX_AUTO_ISOLATIONS_PER_HOUR = 3
isolated_this_hour = 0
audit_log = []

def enrich(alert):
    reputation = {"203.0.113.9": "malicious (seen in 14 feeds)", "10.0.0.5": "internal"}
    alert["ip_reputation"] = reputation.get(alert["ip"], "unknown")
    alert["host_role"] = "server" if alert["host"].startswith(("dc", "erp", "srv")) else "workstation"
    return alert

def playbook(alert):
    global isolated_this_hour
    a = enrich(alert)
    decision = "ticket only"
    if a["rule"] == "ransomware behaviour" and a["confidence"] == "high":
        if a["host"] in ALLOW_NEVER_ISOLATE or a["host_role"] == "server":
            decision = "page on-call for approval to isolate"
        elif isolated_this_hour >= MAX_AUTO_ISOLATIONS_PER_HOUR:
            decision = "rate limit reached: page on-call"
        else:
            isolated_this_hour += 1
            decision = "AUTO-ISOLATED via EDR"
    elif a["ip_reputation"].startswith("malicious"):
        decision = "blocked IP at firewall; ticket for analyst"
    audit_log.append({"alert": a["id"], "host": a["host"], "decision": decision})
    return decision

for alert in [{"id": 1, "rule": "ransomware behaviour", "confidence": "high", "host": "fin-07", "ip": "10.0.0.5"},
              {"id": 2, "rule": "ransomware behaviour", "confidence": "high", "host": "dc01", "ip": "10.0.0.5"},
              {"id": 3, "rule": "C2 connection", "confidence": "medium", "host": "hr-02", "ip": "203.0.113.9"},
              {"id": 4, "rule": "suspicious login", "confidence": "low", "host": "sales-11", "ip": "198.51.100.20"}]:
    print(f"alert {alert['id']} on {alert['host']:8} -> {playbook(alert)}")
print("audit:", json.dumps(audit_log[-1]))
```

```text
alert 1 on fin-07   -> AUTO-ISOLATED via EDR
alert 2 on dc01     -> page on-call for approval to isolate
alert 3 on hr-02    -> blocked IP at firewall; ticket for analyst
alert 4 on sales-11 -> ticket only
audit: {"alert": 4, "host": "sales-11", "decision": "ticket only"}
```

## Scripting in the SOC

Even without a SOAR platform, Python and PowerShell scripts with SIEM, EDR and threat intelligence APIs automate a lot: bulk IOC lookups, exporting alerts for reporting, collecting artefacts with Velociraptor, parsing logs. Keep API keys in a secrets manager (not in scripts), handle rate limits, and put scripts in version control with reviews.

## Measuring automation

Track time saved per playbook, mean time to respond before and after, and failure rates. An automated step that fails silently is worse than a manual one.

## Common mistakes

- **Automating a broken process**, making mistakes faster.
- **Disruptive actions without guardrails or approvals.**
- **No audit trail** of automated actions.
- **Hard-coded credentials** in scripts.
- **Silent failures** when an API changes.

## Try it

Design a playbook for "user reports a phishing email" listing which steps are fully automated and which need an analyst.

Possible answer: automated: parse headers and links, check URL and attachment reputation, sandbox attachments, search for other recipients, reply to the reporter, open a case. If verdict is confidently malicious: purge from all mailboxes and block the sender and URL automatically. Analyst: unclear verdicts, any case where a user clicked or entered credentials (account response), and communication to staff.

## Summary

- SOAR connects tools to automate enrichment, case management, notification and response through playbooks.
- Automate reversible, low-impact steps fully and require approval for disruptive ones, with allow lists, rate limits, logs and undo.
- Scripts and APIs extend automation; keep secrets safe, use version control and monitor for failures.

## Key terms

- **SOAR:** Security orchestration, automation and response.
- **Playbook (automated):** A workflow triggered by an alert.
- **Guardrail:** A limit preventing harmful automated actions.
- **Allow list:** Items exempt from automated actions.
- **Case management:** Tracking investigations and incidents.
