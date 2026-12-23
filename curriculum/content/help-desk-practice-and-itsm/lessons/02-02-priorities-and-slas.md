---
title: Priorities and SLAs
module: 2
position: 2
minutes: 35
objectives:
  - Set priority from impact and urgency
  - Calculate SLA targets in business hours
  - Handle breaches and escalations
skills: [service-desk-operations]
sources:
  - title: "Wikipedia: Service-level agreement"
    url: https://en.wikipedia.org/wiki/Service-level_agreement
  - title: "Atlassian: SLA vs SLO vs SLI"
    url: https://www.atlassian.com/incident-management/kpis/sla-vs-slo-vs-sli
  - title: "Python docs: datetime"
    url: https://docs.python.org/3/library/datetime.html
---

## Why this matters

With fifty tickets in the queue, which comes first: the CEO's printer, a whole branch without internet, or a new hire's software request? A clear, agreed **priority** scheme answers this fairly and consistently, and **service level agreements** (SLAs) tell users what to expect and give the desk measurable targets.

## Impact × urgency

- **Impact**: how much damage? Number of users, critical services, money, safety, legal or reputational effects.
- **Urgency**: how fast will damage grow? Deadlines, workarounds available, time-sensitive processes.

| Urgency ↓ / Impact → | High (many users, critical service) | Medium (team, important service) | Low (one user, minor) |
|---|---|---|---|
| **High** (no workaround, immediate deadline) | P1 Critical | P2 High | P3 Medium |
| **Medium** | P2 High | P3 Medium | P4 Low |
| **Low** (workaround exists, can wait) | P3 Medium | P4 Low | P5 Planning |

Priority is about **business impact**, not seniority or volume of complaints; organisations may define VIP handling explicitly, but it should be a documented rule, not shouting.

## SLA targets

An SLA defines targets per priority, typically for **first response** and **resolution**, and the **hours of service** they're measured in:

| Priority | First response | Resolution target | Clock |
|---|---|---|---|
| P1 | 15 minutes | 4 hours | 24×7 |
| P2 | 30 minutes | 8 business hours | Mon–Fri 09:00–18:00 |
| P3 | 4 business hours | 3 business days | Business hours |
| P4 | 1 business day | 10 business days | Business hours |

Internally, **OLAs** (operational level agreements) set targets between IT teams, and **underpinning contracts** with vendors must support the SLA.

## Calculating due times in business hours

Business-hours SLAs skip nights, weekends and holidays, which ITSM tools calculate automatically; it helps to understand the logic:

```python
from datetime import datetime, timedelta, date

HOLIDAYS = {date(2026, 12, 31)} | {date(2027, 1, d) for d in range(1, 9)}   # example New Year break
OPEN, CLOSE = 9, 18                                      # business hours 09:00-18:00

def is_business_day(d): return d.weekday() < 5 and d not in HOLIDAYS

def add_business_hours(start: datetime, hours: float) -> datetime:
    remaining = timedelta(hours=hours)
    t = start
    while True:
        if not is_business_day(t.date()) or t.hour >= CLOSE:
            t = datetime.combine(t.date() + timedelta(days=1), datetime.min.time()).replace(hour=OPEN); continue
        if t.hour < OPEN:
            t = t.replace(hour=OPEN, minute=0, second=0); continue
        end_of_day = t.replace(hour=CLOSE, minute=0, second=0)
        if t + remaining <= end_of_day:
            return t + remaining
        remaining -= end_of_day - t
        t = end_of_day

PRIORITY = {("high", "high"): "P1", ("high", "medium"): "P2", ("medium", "high"): "P2", ("high", "low"): "P3",
            ("medium", "medium"): "P3", ("low", "high"): "P3", ("medium", "low"): "P4", ("low", "medium"): "P4", ("low", "low"): "P5"}
TARGET = {"P2": 8, "P3": 27, "P4": 90}                   # resolution in business hours (3 days = 27 h, 10 days = 90 h)

tickets = [
    ("Branch Kazan without internet", "high", "medium", datetime(2026, 12, 30, 16, 30)),
    ("Finance share access request",  "low", "medium",  datetime(2026, 12, 30, 17, 45)),
    ("Projector in room 4 flickers",  "low", "low",     datetime(2026, 12, 28, 10, 0)),
    ("CRM slow for sales team",       "medium", "medium", datetime(2026, 12, 25, 11, 0)),
]
for title, impact, urgency, opened in tickets:
    p = PRIORITY[(impact, urgency)]
    due = add_business_hours(opened, TARGET[p]) if p in TARGET else None
    print(f"{p}  {title:32} opened {opened:%a %d.%m %H:%M} -> due {due:%a %d.%m %H:%M}" if due else f"{p}  {title:32} planned work, no resolution target")
```

```text
P2  Branch Kazan without internet    opened Wed 30.12 16:30 -> due Mon 11.01 15:30
P4  Finance share access request     opened Wed 30.12 17:45 -> due Fri 22.01 17:45
P5  Projector in room 4 flickers     planned work, no resolution target
P3  CRM slow for sales team          opened Fri 25.12 11:00 -> due Wed 30.12 11:00
```

The P2 opened on 30 December at 16:30 isn't due until 11 January: only 1.5 business hours remain on 30 December, and the New Year break in this example calendar (31 December to 8 January) stops the business-hours clock, which is exactly why P1/P2 services often need 24×7 cover or an on-call rota. Make sure the calendar in your ITSM tool includes public holidays (in Russia, the long New Year break and moved working days).

## Breaches and escalation

- Monitor tickets **approaching** breach (for example at 75% of the target) and act: escalate, reassign, inform the user.
- **Automatic escalations**: notifications to team leads, on-call engineers or managers.
- After breaches, review causes (staffing, skills, dependencies) rather than blaming individuals; repeated breaches may mean targets or resources need changing.
- Avoid gaming: pausing clocks without reason or splitting tickets to look good destroys trust in the numbers.

## Common mistakes

- **Priority by who shouts loudest** or by job title.
- **Everything P1**, so nothing is.
- **Calendars without holidays**, producing impossible due times.
- **Measuring only resolution time**, ignoring response and communication.
- **Hiding breaches** with Pending.

## Try it

A ticket: "Payroll export fails for all branches; payroll must be sent to the bank by 15:00 today; no workaround." What priority, and what would you do in the first 15 minutes?

Possible answer: impact high (all branches, critical financial process) and urgency high (fixed deadline, no workaround): P1. Immediately assign to the payroll application team and its on-call engineer, notify the incident manager or team lead (possibly declaring a major incident, lesson 4.1), inform the payroll manager of the response and next update time, and record exact error messages and when it started.

## Summary

- Priority comes from impact × urgency in an agreed matrix, based on business effect.
- SLAs set response and resolution targets per priority and service hours, supported by OLAs and contracts.
- Business-hours calculations depend on calendars and holidays; watch approaching breaches, escalate early and review honestly.

## Key terms

- **Impact / urgency:** Extent of damage / speed at which it grows.
- **Priority:** The order of handling derived from impact and urgency.
- **SLA:** Service level agreement with users or customers.
- **OLA:** Operational level agreement between internal teams.
- **Breach:** Missing an SLA target.
