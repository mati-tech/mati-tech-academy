---
title: Alert triage
module: 2
position: 3
minutes: 30
objectives:
  - Triage alerts consistently
  - Enrich alerts with context
  - Decide escalate, close or monitor
skills: [security-monitoring-detection, incident-response-handling]
sources:
  - title: "VirusTotal documentation"
    url: https://docs.virustotal.com/
  - title: "AbuseIPDB"
    url: https://www.abuseipdb.com/
  - title: "SANS: Intrusion discovery cheat sheets"
    url: https://www.sans.org/posters/
---

## Why this matters

Triage is the first human decision about an alert, and it happens hundreds of times a day. Too slow, and the queue grows; too hasty, and a real intrusion is closed as "false positive". A consistent method makes triage fast, defensible and teachable.

## A triage method

For every alert, answer five questions, recording the answers in the ticket:

1. **What exactly fired?** Read the rule and its description; look at the raw event, not just the alert title.
2. **Who and what is involved?** User (role, privileges, normal behaviour), host (server or laptop, owner, criticality), process, IPs and domains.
3. **Is it expected?** Change tickets, known admin tools, scheduled jobs, the user's normal pattern.
4. **What happened before and after?** A ±30-minute window on the same host and user: logons, processes, network connections, file writes.
5. **What's the verdict?** True positive (escalate or respond), benign true positive (real activity, but authorised), false positive (the rule matched wrongly: tune it), or needs more data.

## Enrichment

Context turns a bare alert into a decision:

- **Reputation**: VirusTotal for hashes and URLs, AbuseIPDB and threat intel platforms for IPs and domains, domain age (newly registered domains are suspicious).
- **Asset and identity data**: CMDB, HR data, privileged group membership.
- **History**: has this rule fired for this host before? What did we decide?

```python
alerts = [
    {"id": 101, "rule": "Office spawns PowerShell", "host": "fin-07", "user": "anna", "domain": "invoice-pay-2026.top", "encoded_cmd": True},
    {"id": 102, "rule": "New service installed", "host": "web-01", "user": "deploy", "domain": None, "encoded_cmd": False},
    {"id": 103, "rule": "Login from new country", "host": None, "user": "oleg", "domain": None, "encoded_cmd": False},
]
assets = {"fin-07": {"criticality": "high", "owner": "finance"}, "web-01": {"criticality": "high", "owner": "it"}}
users = {"anna": {"privileged": False, "travelling": False}, "deploy": {"privileged": True, "travelling": False},
         "oleg": {"privileged": False, "travelling": True}}
domain_age_days = {"invoice-pay-2026.top": 3}
change_tickets = {("web-01", "deploy")}                    # approved maintenance today

def triage(a):
    score, notes = 0, []
    if a["encoded_cmd"]: score += 40; notes.append("encoded command line")
    if a["domain"] and domain_age_days.get(a["domain"], 9999) < 30: score += 30; notes.append(f"domain {domain_age_days[a['domain']]} days old")
    if a["host"] and assets[a["host"]]["criticality"] == "high": score += 15; notes.append("critical host")
    if users[a["user"]]["privileged"]: score += 15; notes.append("privileged user")
    if (a["host"], a["user"]) in change_tickets: score -= 50; notes.append("matches approved change")
    if users[a["user"]]["travelling"] and a["rule"] == "Login from new country": score -= 30; notes.append("user is on a known business trip")
    verdict = "ESCALATE" if score >= 60 else "investigate further" if score >= 30 else "close (document why)"
    return score, verdict, notes

for a in alerts:
    score, verdict, notes = triage(a)
    print(f"#{a['id']} {a['rule']:26} score {score:3} -> {verdict:20} | {'; '.join(notes)}")
```

```text
#101 Office spawns PowerShell   score  85 -> ESCALATE             | encoded command line; domain 3 days old; critical host
#102 New service installed      score -20 -> close (document why) | critical host; privileged user; matches approved change
#103 Login from new country     score -30 -> close (document why) | user is on a known business trip
```

Scores like these come from a SOAR playbook or the SIEM's risk engine; they **prioritise** the queue but don't replace the analyst's judgement. Alert 103 still deserves a quick check that the login country matches the trip.

## Escalation and documentation

- Escalate with a **clear summary**: what, who, when, evidence links, what you've already checked, your assessment.
- Note the verdict reason for every closed alert: it's evidence for audits and the data detection engineers need for tuning.
- When in doubt, escalate. A wasted 10 minutes of a Tier 2 analyst is cheaper than a missed intrusion.
- Never take disruptive action (blocking accounts, wiping machines) outside the playbook without approval.

## Common mistakes

- **Closing by alert title** without reading the event.
- **Checking only one indicator** ("the IP is clean, so it's fine").
- **No timeline** around the alert.
- **Undocumented closures.**
- **Pasting sensitive files into public sandboxes** (submitting a confidential document to VirusTotal makes it available to others).

## Try it

An alert says "Rare process network connection: `rundll32.exe` to 185.220.101.4:443" on a laptop at 02:40. What do you check before deciding?

Possible answer: the process tree (what launched `rundll32` and with which DLL and arguments), the destination's reputation (the range is often used by Tor exit nodes), the user and whether they were active at 02:40, other connections from the host to the same IP (regular beaconing), new files, scheduled tasks or services around that time. `rundll32` making outbound connections at night with no user activity is a strong sign of malware; escalate and isolate per playbook.

## Summary

- Triage every alert with the same five questions: what fired, who and what, expected or not, before and after, verdict.
- Enrich with reputation, asset, identity, change and history data; use scores to prioritise, not to decide.
- Escalate with clear summaries, document every closure, and escalate when unsure.

## Key terms

- **Triage:** Rapid assessment and prioritisation of alerts.
- **Benign true positive:** A correct detection of authorised activity.
- **Enrichment:** Adding context to an alert.
- **Escalation:** Passing an alert to a higher tier or incident process.
- **Process tree:** The chain of parent and child processes.
