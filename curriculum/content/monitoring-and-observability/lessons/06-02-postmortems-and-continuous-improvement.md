---
title: Postmortems and continuous improvement
module: 6
position: 2
minutes: 25
objectives:
  - Write a blameless postmortem with timeline, impact and contributing factors
  - Turn findings into prioritised, owned action items
  - Track reliability over time and share lessons across teams
skills: [slo-alerting-incidents]
sources:
  - title: "Google SRE book: Postmortem Culture"
    url: https://sre.google/sre-book/postmortem-culture/
  - title: "Google SRE workbook: Postmortem example"
    url: https://sre.google/workbook/postmortem-culture/
  - title: "Atlassian: Incident postmortems"
    url: https://www.atlassian.com/incident-management/postmortem
---

## Why this matters

Every incident is expensive. The only way to get value from it is to learn something that prevents the next one or makes it shorter. Teams that skip postmortems, or use them to find someone to blame, repeat the same outages; teams with a blameless learning habit get steadily more reliable.

## Blameless means systems, not people

People act reasonably given what they knew, the tools they had and the pressure they were under. "Ahmad ran the wrong command" ends the learning; "the command for staging and production looked identical, ran without confirmation, and the runbook didn't mention the difference" leads to fixes. Blame makes people hide information, which makes the next incident worse.

## When to write one

For every SEV1/SEV2, any incident that used a significant part of an error budget, data loss, security incidents, and near misses worth learning from. Write it within a few days, while memory is fresh.

## A template

```text
Title: Checkout failures after payments 2.3.0 release, 2026-03-14
Severity: SEV2      Duration: 14:05–14:31 UTC (26 min)      Authors: …

Summary
  For 26 minutes, about 30% of checkout attempts failed or took more than 5 s.

Impact
  ~4,100 failed checkouts; ~8% of the monthly error budget used; 37 support tickets.

Timeline (UTC)
  14:03  payments 2.3.0 deployed (automated rollout)
  14:05  p99 latency rises; error rate 4%
  14:09  CheckoutErrorBudgetBurnFast pages on-call (Sara)
  14:14  Incident declared SEV2; Sara IC; Farid investigates
  14:22  Trace shows fraud_check span 1.1 s; logs show model reload on every request
  14:24  Decision: roll back payments to 2.2.4
  14:31  Error rate and latency back to normal; monitoring continues
  15:10  Incident closed

Root cause and contributing factors
  - The new fraud client created a new model loader per request (no caching).
  - Load tests for payments use a stub fraud service, so the change wasn't exercised.
  - Canary analysis wasn't enabled for payments; the release went to 100% in 2 minutes.
  - Detection took 4 minutes; diagnosis 13 minutes (good: exemplars and trace-to-logs links worked).

What went well / what didn't / where we got lucky
  …

Action items
  [P1] Cache the fraud model client; add a regression test         owner: Farid   due: 03-21
  [P1] Enable canary analysis for payments (10% for 15 min)          owner: Laila   due: 03-28
  [P2] Load tests use the real fraud service in staging               owner: Rahim   due: 04-11
  [P3] Add fraud_check latency panel to the payments dashboard        owner: Sara    due: 03-21
```

"Root cause" is usually several **contributing factors**: a technical trigger plus the gaps that let it reach users and slowed recovery. Asking "why?" repeatedly ("five whys") helps, but don't stop at the first human action.

## Making action items count

- Few, specific, **owned** and **dated**; tracked in the normal backlog with priority.
- Prefer fixes that remove a whole class of problems (canary releases, guard rails, automation) over "be more careful".
- Review open postmortem actions regularly; an action never done is a lesson not learned.

## Improving over time

- Track **incident count and severity**, **MTTD**, **MTTR**, error budget use and pages per shift, by quarter.
- Hold a short **postmortem review** meeting so other teams learn too; keep a searchable archive.
- Look for **patterns**: many incidents after deployments → invest in progressive delivery; slow detection → better SLO alerts; slow diagnosis → better correlation and runbooks.
- Celebrate good responses and good postmortems, not heroics.

## Common mistakes

- **Blaming individuals**, or punishing people for honest mistakes.
- **"Human error" as the root cause.**
- **Action items without owners or dates.**
- **Writing postmortems that nobody reads.**

## Try it

1. Rewrite this finding blamelessly: "Jamal forgot to renew the certificate."
2. For the example incident above, which single action would you prioritise, and why?

Possible answers: 1. "The certificate was renewed manually by one person, with a calendar reminder; there was no automatic renewal and no alert on expiry, so when the reminder was missed during leave, the certificate expired." (Actions: automate renewal with cert-manager or ACME, alert 14 days before expiry.) 2. Enabling canary analysis: it would have limited impact to 10% of traffic and rolled back automatically for this and many future faulty releases, not just this bug.

## Summary

- Blameless postmortems focus on systems and conditions, so people share what really happened.
- Include summary, impact, timeline, contributing factors, what went well and owned, dated action items.
- Prioritise fixes that prevent classes of problems; track actions and reliability trends; share lessons.

## Key terms

- **Postmortem:** A written review of an incident and its lessons.
- **Blameless:** Focusing on system causes rather than individual fault.
- **Contributing factor:** A condition that made an incident possible or worse.
- **Action item:** A concrete, owned task arising from a postmortem.
- **Near miss:** An event that could have caused an incident but didn't.
