---
title: Incident management and major incidents
module: 4
position: 1
minutes: 35
objectives:
  - Restore service quickly
  - Run a major incident
  - Communicate during outages
skills: [itsm-processes]
sources:
  - title: "Atlassian: Incident management handbook"
    url: https://www.atlassian.com/incident-management/handbook
  - title: "PagerDuty Incident Response documentation"
    url: https://response.pagerduty.com/
  - title: "Google SRE book: Managing incidents"
    url: https://sre.google/sre-book/managing-incidents/
---

## Why this matters

Incident management is about one thing: **restoring normal service as quickly as possible** with minimal business impact. Most incidents are routine, but when email, payments or a whole site goes down, the difference between a 20-minute and a 4-hour outage is usually organisation, not technical brilliance: who leads, who fixes, who communicates.

## The incident flow

1. **Detect and log**: from users, monitoring alerts or the desk noticing a pattern ("third call about VPN in five minutes").
2. **Categorise and prioritise** (lessons 2.2–2.3).
3. **Diagnose**: Tier 1 checks known errors and knowledge articles; escalate with evidence.
4. **Resolve and recover**: apply a fix or **workaround**; restoring service comes before finding the root cause.
5. **Close** with user confirmation and correct resolution data.

Link duplicate tickets from affected users to one **parent incident**, so everyone receives updates and the team works on one record.

## Major incidents

A **major incident** has significant business impact (P1): many users, critical services, money, safety or reputation at risk. It needs a separate, faster procedure:

| Role | Responsibility |
|---|---|
| **Incident commander / manager** | Leads, coordinates, decides; doesn't fix things personally |
| **Technical lead(s)** / resolvers | Diagnose and fix |
| **Communications lead** | Updates users, management, customers, status page |
| **Scribe** | Keeps a timeline of actions and decisions |
| Service desk | Links incoming tickets, gives users consistent messages, reports new symptoms |

Practices that work:

- **Declare early**: it's cheaper to stand down a major incident than to declare it late.
- One **bridge** (call or chat channel) and one **incident record**.
- Regular **status updates** at a fixed cadence (for example every 30 minutes), even when there's nothing new.
- Prefer **reversible mitigations** (roll back the last change, fail over, disable a feature) over risky fixes under pressure.
- After resolution: a **blameless post-incident review** with timeline, causes, what went well, and actions (feeding problem management).

## Communicating during outages

```text
[Update 3 — 10:45] Email delays for all staff
Impact: Incoming external email is delayed by up to 40 minutes. Internal email and Teams work normally.
What we're doing: The messaging team has identified a problem with the mail filtering service and is moving traffic to the backup gateway.
What you can do: For urgent external messages, use Teams or phone. No need to report this issue again.
Next update: 11:15 or sooner if resolved.
```

Good updates state **impact in user terms**, current actions, workarounds, and the **next update time**. Avoid speculation about causes and blame. Put the message on the status page, the service desk phone greeting and the portal banner, so users don't need to call.

## Measuring incidents

- **MTTA** (mean time to acknowledge), **MTTR** (mean time to restore/resolve), number of incidents by service and priority, SLA compliance.
- Major incidents: duration, customer impact, time to declare, time to first communication.

```python
import pandas as pd

log = pd.DataFrame({
    "id": ["INC-101", "INC-102", "INC-103", "INC-104", "INC-105"],
    "priority": ["P1", "P2", "P2", "P3", "P1"],
    "opened": pd.to_datetime(["2026-12-01 09:02", "2026-12-02 14:10", "2026-12-05 11:00", "2026-12-07 16:20", "2026-12-15 08:45"]),
    "acknowledged": pd.to_datetime(["2026-12-01 09:06", "2026-12-02 14:35", "2026-12-05 11:12", "2026-12-08 09:30", "2026-12-15 08:58"]),
    "restored": pd.to_datetime(["2026-12-01 10:20", "2026-12-02 19:40", "2026-12-05 13:05", "2026-12-09 12:00", "2026-12-15 11:30"]),
})
log["tta_min"] = (log["acknowledged"] - log["opened"]).dt.total_seconds() / 60
log["ttr_h"] = (log["restored"] - log["opened"]).dt.total_seconds() / 3600
print(log[["id", "priority", "tta_min", "ttr_h"]].round(1).to_string(index=False))
print("\nby priority:\n", log.groupby("priority").agg(incidents=("id", "count"), MTTA_min=("tta_min", "mean"), MTTR_h=("ttr_h", "mean")).round(1))
```

```text
     id priority  tta_min  ttr_h
INC-101       P1      4.0    1.3
INC-102       P2     25.0    5.5
INC-103       P2     12.0    2.1
INC-104       P3   1030.0   43.7
INC-105       P1     13.0    2.8

by priority:
           incidents  MTTA_min  MTTR_h
priority                             
P1                2       8.5     2.0
P2                2      18.5     3.8
P3                1    1030.0    43.7
```

(These are calendar times; business-hours SLAs would measure P3 differently, as in lesson 2.2.)

## Common mistakes

- **Looking for root cause** while users stay down instead of restoring first.
- **No single leader**, so everyone fixes and nobody coordinates.
- **Silence** during outages, flooding the desk with calls.
- **Declaring major incidents late.**
- **Blame-focused reviews** that hide the real causes.

## Try it

At 09:10, the desk receives eight calls in five minutes: "1C is not opening" from three offices. What do you do in the next ten minutes?

Possible answer: log a parent incident ("1C unavailable — 3 offices, since ~09:05") and link the calls; check monitoring and recent changes; notify the 1C/application team and the incident manager and propose declaring a major incident (critical business system, many users); publish a short message (status page, phone greeting, portal banner) with impact and the next update time; tell callers the issue is known and they don't need to call again; record new symptoms for the resolvers.

## Summary

- Incident management restores service fast: detect, log, prioritise, diagnose, resolve with fixes or workarounds, close; link duplicates to a parent.
- Major incidents need clear roles (commander, resolvers, communications, scribe), early declaration, one bridge, reversible mitigations and blameless reviews.
- Communicate impact, actions, workarounds and next update times; measure MTTA, MTTR and SLA compliance.

## Key terms

- **Major incident:** An incident with significant business impact needing a special procedure.
- **Incident commander:** The person coordinating a major incident.
- **Workaround:** A way to reduce impact before the cause is fixed.
- **MTTA / MTTR:** Mean time to acknowledge / restore.
- **Post-incident review:** A blameless analysis after an incident.
- **Status page:** A public or internal page showing service status and updates.
