---
title: The ticket lifecycle
module: 2
position: 1
minutes: 30
objectives:
  - Log complete tickets
  - Move tickets through statuses
  - Close tickets properly
skills: [service-desk-operations]
sources:
  - title: "Atlassian: Incident management process"
    url: https://www.atlassian.com/incident-management
  - title: "GLPI documentation: tickets"
    url: https://glpi-user-documentation.readthedocs.io/
  - title: "Wikipedia: Issue tracking system"
    url: https://en.wikipedia.org/wiki/Issue_tracking_system
---

## Why this matters

A ticket is the memory of the service desk: what the user needed, what was done, by whom and when. Complete, accurate tickets make hand-overs smooth, let others solve similar problems faster, feed reports and protect everyone when questions come later. Sloppy tickets create repeated questions, lost work and wrong statistics.

## What a complete ticket contains

| Field | Example |
|---|---|
| Requester and contact | Anna Petrova, Finance, +7 495 …, anna.p@company.ru |
| Verified identity | "Verified via callback to HR-listed number" |
| Channel | Phone |
| Type | Incident |
| Short summary | "Outlook prompts for password repeatedly — Finance, since 09:00" |
| Description | Symptoms in the user's words, error messages (copy exact text or a screenshot), when it started, what changed, steps to reproduce |
| Impact and urgency | Whole Finance team (12 people), month-end closing today |
| Priority | P2 (lesson 2.2) |
| Category and service | Email / Microsoft 365 |
| Configuration item (CI) | Laptop FIN-LT-0231, user mailbox |
| Assignment | Service desk → Messaging team |
| Work log | Every action and result, timestamped |
| Resolution and closure code | "Expired app password in saved credentials; removed; resolved by agent" |

A good **summary line** lets anyone scanning the queue understand the ticket: *what* is wrong, *for whom*, *since when*.

## Statuses

A typical lifecycle:

```text
New → Assigned → In progress ⇄ Pending (waiting for user / vendor / change) → Resolved → Closed
                         ↘ Escalated (reassigned to another team) ↗
```

- **Pending** stops or pauses the SLA clock only for legitimate reasons (waiting for the user's reply), defined in the SLA.
- **Resolved** means the fix is in place and the user has been told; **Closed** happens after confirmation or an agreed period (for example 3 working days) without complaint.
- **Reopen** if the problem returns within the period, rather than opening a new ticket; reopen rates are a quality signal.
- **Parent/child** and **linked** tickets connect duplicates to a major incident or a problem record.

## Working the queue

- Pick up tickets by **priority and SLA due time**, not by what looks easiest.
- **Own** a ticket you accept until it's resolved or properly handed over; don't let it sit.
- **Update** at agreed intervals, even if the update is "still waiting for the vendor; next check at 14:00".
- On **hand-over** (shift change, escalation), leave a clear summary: findings, what was tried, what's next.

## Closing well

- Confirm with the user (or apply the auto-close rule).
- Record the **resolution** clearly and choose the right **closure code** (resolved by workaround, by change, user error/training, duplicate, cancelled).
- **Link** or create a knowledge article if the fix is reusable (lesson 5.1).
- Note anything suggesting a **problem** (lesson 4.2): "third time this month for this printer model".

## Common mistakes

- **Vague summaries** ("help", "issue", "not working").
- **Missing exact error messages.**
- **Tickets stuck in Pending** to hide SLA breaches.
- **New tickets for reopened issues**, hiding repeat failures.
- **Resolution notes like "fixed".**

## Try it

A user calls: "My computer is broken." Write the summary line and three questions you'd ask before logging details.

Possible answer: after questions such as "What exactly happens when you start it: lights, sounds, messages?", "Did anything change recently: updates, drops, liquid, new software?", "Can you work on another device for now, and is anyone else affected?", a summary like "Laptop FIN-LT-0231 shows blue screen 'CRITICAL_PROCESS_DIED' on startup since today's update — 1 user, can't work".

## Summary

- Complete tickets record who, what, impact, priority, CI, actions and resolution; the summary line says what, for whom, since when.
- Move tickets through clear statuses, use Pending honestly, reopen rather than duplicate, and link related tickets.
- Own tickets, update regularly, hand over clearly and close with confirmation, a real resolution and knowledge links.

## Key terms

- **Ticket:** A record of a contact and the work done on it.
- **Configuration item (CI):** A component managed to deliver a service (device, application, account).
- **Pending:** A status waiting on someone outside the assigned team.
- **Closure code:** A category describing how a ticket ended.
- **Reopen rate:** The share of tickets reopened after resolution.
