---
title: ITSM tools and automation
module: 5
position: 2
minutes: 30
objectives:
  - Configure an ITSM tool
  - Automate routing, notifications and SLAs
  - Use a CMDB to support tickets
skills: [itsm-processes]
sources:
  - title: "Jira Service Management documentation"
    url: https://support.atlassian.com/jira-service-management-cloud/
  - title: "GLPI project"
    url: https://glpi-project.org/
  - title: "iTop by Combodo"
    url: https://www.combodo.com/itop
---

## Why this matters

ITSM tools are where the desk's work happens: tickets, queues, SLAs, knowledge, catalogues, assets and reports. A well-configured tool makes good practice the default (required fields, automatic routing, SLA timers); a badly configured one buries agents in clicks and produces data nobody trusts.

## The landscape

| Tool | Notes |
|---|---|
| ServiceNow | Enterprise platform, very configurable, expensive |
| Jira Service Management | Popular with software teams; free tier for small teams |
| Freshservice, Zendesk, ManageEngine ServiceDesk Plus | Mid-market SaaS and on-premises options |
| GLPI | Open source, asset management + helpdesk, common in Europe and Russia |
| iTop | Open source ITSM with a strong CMDB (by Combodo) |
| Zammad, osTicket | Open source ticketing |
| Russian vendors (for example Naumen Service Desk, SimpleOne, Okdesk) | Often chosen for import substitution and data localisation requirements |

Choose by processes needed, integrations (email, chat, identity, monitoring, CMDB), data location and compliance, cost and the team's ability to maintain it.

## Configuration essentials

- **Channels**: email-to-ticket, portal, chat widget, phone integration (CTI), messengers.
- **Forms and request types** with required fields per type (lesson 2.3).
- **Queues and views** by team, priority and SLA status.
- **SLA policies** with calendars, holidays and pause conditions (lesson 2.2).
- **Workflows**: statuses, transitions, approvals.
- **Automation rules**: "when ticket created with category VPN → assign Network team"; "when status Pending for 3 days → remind requester; after 7 days → resolve with note"; "when P1 created → page on-call and notify incident manager".
- **Notifications** that inform without spamming (status changes, comments, approvals).
- **Roles and permissions**: agents, team leads, approvers, requesters; least privilege for sensitive tickets (HR, security).

## The CMDB

A **configuration management database** records configuration items (laptops, servers, applications, services, licences) and their **relationships** ("1C service runs on servers APP-01 and DB-02, used by Finance"). For the desk it answers: which device does this user have, what's under warranty, what else is affected if this server is down, what changed recently. It's only useful if **accurate**: populate it automatically (discovery tools, MDM, cloud APIs) and reconcile regularly.

## Automation example

ITSM tools expose REST APIs for integrations: monitoring creating incidents, HR systems creating onboarding requests, scripts updating tickets. Here is the logic of a "stale ticket" rule, the kind you'd configure in the tool or run via its API:

```python
from datetime import datetime, timedelta

now = datetime(2026, 12, 23, 10, 0)
tickets = [
    {"id": "INC-201", "status": "Pending (user)", "updated": now - timedelta(days=2), "reminders": 0},
    {"id": "INC-202", "status": "Pending (user)", "updated": now - timedelta(days=4), "reminders": 0},
    {"id": "INC-203", "status": "Pending (user)", "updated": now - timedelta(days=8), "reminders": 1},
    {"id": "REQ-310", "status": "In progress",    "updated": now - timedelta(days=6), "reminders": 0},
    {"id": "INC-204", "status": "Pending (vendor)", "updated": now - timedelta(days=10), "reminders": 0},
]

def stale_actions(t):
    age = (now - t["updated"]).days
    if t["status"] == "Pending (user)":
        if age >= 7 and t["reminders"] >= 1: return "resolve: 'No reply after reminder; reply to reopen within 5 days'"
        if age >= 3 and t["reminders"] == 0: return "remind requester"
    if t["status"] == "Pending (vendor)" and age >= 7: return "notify team lead: chase vendor"
    if t["status"] == "In progress" and age >= 5: return "notify assignee: no update for 5+ days"
    return "no action"

for t in tickets:
    print(f"{t['id']:8} {t['status']:17} {(now - t['updated']).days:2} days -> {stale_actions(t)}")
```

```text
INC-201  Pending (user)     2 days -> no action
INC-202  Pending (user)     4 days -> remind requester
INC-203  Pending (user)     8 days -> resolve: 'No reply after reminder; reply to reopen within 5 days'
REQ-310  In progress        6 days -> notify assignee: no update for 5+ days
INC-204  Pending (vendor)  10 days -> notify team lead: chase vendor
```

Automate after the process is clear and agreed ("optimise, then automate"), and log automated actions in the ticket so people can see what happened and why.

## Common mistakes

- **Too many required fields**, so agents type rubbish to proceed.
- **Notification overload.**
- **A CMDB filled once** and never updated.
- **Automation nobody understands**, closing tickets unexpectedly.
- **Choosing a tool before defining processes.**

## Try it

Configure three automation rules for a small company's GLPI or Jira Service Management instance.

Possible answer: (1) on creation from the "New starter" form, create child tasks for identity, desktop and facilities and notify the hiring manager; (2) on creation of any ticket with priority P1, notify the on-call engineer by SMS/messenger and the IT manager, and post to the incident channel; (3) tickets in "Pending (user)" for 3 business days send a reminder, and after 7 business days resolve with a message explaining how to reopen.

## Summary

- ITSM tools range from enterprise platforms to open-source GLPI and iTop and regional vendors; choose by processes, integrations, compliance and cost.
- Configure channels, forms, queues, SLAs, workflows, automation, notifications and permissions to make good practice the default.
- A CMDB with accurate CIs and relationships supports diagnosis and impact analysis; automate clear processes and log automated actions.

## Key terms

- **ITSM tool:** Software supporting service management processes.
- **Automation rule:** A condition-action rule executed by the tool.
- **CMDB:** Configuration management database.
- **Configuration item (CI):** A managed component and its attributes.
- **Discovery:** Automatically finding and recording CIs.
