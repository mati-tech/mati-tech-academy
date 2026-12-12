---
title: On-call and incident response
module: 4
position: 3
minutes: 30
objectives:
  - Set up a fair, sustainable on-call rotation
  - Run an incident with clear roles, severity levels and communication
  - Mitigate first and investigate later
  - Write runbooks that help at 3 a.m.
skills: [slo-alerting-incidents]
sources:
  - title: "Google SRE book: Managing Incidents"
    url: https://sre.google/sre-book/managing-incidents/
  - title: "PagerDuty Incident Response documentation"
    url: https://response.pagerduty.com/
  - title: "Google SRE book: Being On-Call"
    url: https://sre.google/sre-book/being-on-call/
---

## Why this matters

When the payment system is down, every minute costs money and trust. Teams that recover fast aren't the ones with heroes; they have a practised process: someone clearly in charge, users kept informed, a bias towards restoring service quickly, and runbooks ready.

## On-call that people can sustain

- A **rotation** of at least 4–6 people (fewer means burnout), usually one week each, with a primary and a secondary.
- **Handover** at each change: open issues, recent changes, noisy alerts.
- **Compensation** and time off after bad nights; follow local labour rules.
- Laptop, access, VPN, phone numbers and escalation contacts ready and tested **before** the shift.
- Track load (pages per shift, night-time pages) and fix the causes; on-call shouldn't be a permanent emergency.

## Severity levels

Agree them in advance, for example:

| Level | Example | Response |
| --- | --- | --- |
| SEV1 | Payments down for everyone; data loss or breach | All hands, incident commander, status page, leadership informed |
| SEV2 | Major feature degraded for many users | Incident commander, regular updates |
| SEV3 | Minor impact, workaround exists | Owning team during working hours |

## Roles in a major incident

- **Incident commander (IC):** coordinates, decides, keeps the big picture; doesn't do the hands-on debugging.
- **Operations/technical lead:** investigates and makes changes, with helpers.
- **Communications lead:** updates the status page, customers and stakeholders at a set interval (for example every 30 minutes, even if "no news").
- **Scribe:** records a timeline of what was observed, decided and done (crucial for the postmortem).

In a small team one person may hold several roles, but say explicitly who is IC.

## The flow

1. **Detect** (alert or report) and **acknowledge** within minutes.
2. **Declare** an incident and its severity; open a channel or call (`#inc-2026-03-14-payments`).
3. **Assess impact:** who is affected, since when, how badly? (Dashboards, SLOs.)
4. **Mitigate first:** roll back the last deploy, fail over, disable the feature flag, scale up, block abusive traffic. Restoring service beats understanding the cause.
5. **Communicate** regularly, in plain language.
6. **Resolve** and monitor to confirm.
7. **Follow up:** postmortem (module 6) and action items.

"What changed?" is the first question: deployments, configuration, infrastructure, traffic, dependencies.

## Runbooks

A runbook for each alert, written for someone tired who didn't build the service:

```text
# Runbook: CheckoutErrorBudgetBurnFast

What it means: checkout requests are failing at > 14x the SLO budget rate.
User impact: customers can't complete purchases.

1. Check the checkout dashboard (link). Is the error rate still high? Which routes/status codes?
2. Was there a deployment in the last hour? (annotation / `kubectl rollout history deploy/checkout -n shop`)
   → If yes and errors started after it: roll back (`kubectl rollout undo deploy/checkout -n shop`
     or revert the commit in shop-deploy) and watch for 10 minutes.
3. Check dependencies: payments dashboard, database dashboard, provider status page (link).
   → Payment provider down: enable the fallback provider flag `payments.fallback=true` (how: link).
4. Still unclear: page the secondary and the payments team (escalation policy link).
Owner: commerce team. Last reviewed: 2026-02-10.
```

Keep runbooks next to the alert (`runbook_url`), test them in game days, and automate steps that are always the same.

## Practise

- **Game days:** break something in staging (or production carefully) and respond as if real.
- **Chaos engineering** tools (LitmusChaos, Chaos Mesh, AWS FIS) inject failures to test resilience and response.
- Review recent incidents in team meetings.

## Common mistakes

- **Everyone debugging, nobody coordinating**, nobody talking to customers.
- **Investigating the root cause while users are still down** instead of rolling back.
- **Runbooks that are out of date** or assume knowledge the responder doesn't have.
- **Two-person rotations** that burn people out.

## Try it

1. Payments fail for all users 5 minutes after a deployment. You're on call. List your first five actions.
2. Write the first status-page update for that incident.

Possible answers: 1. Acknowledge the page; declare a SEV1 and open the incident channel, naming yourself IC (or handing IC to someone) and calling the secondary; confirm impact on the dashboard; roll back the deployment; post a status update and set a reminder for the next one, then watch the error rate recover. 2. "We're investigating a problem preventing payments from completing, which started at 14:05 UTC. Our team is working on a fix. Next update by 14:45 UTC." (Plain, honest, with a time for the next update; no blame or speculation.)

## Summary

- Sustainable on-call needs enough people, handovers, tools ready and attention to alert load.
- Use severity levels and clear roles: incident commander, technical lead, communications, scribe.
- Mitigate first (rollback, failover, flags), communicate on a schedule, then investigate.
- Keep tested runbooks linked from alerts; practise with game days.

## Key terms

- **On-call rotation:** A schedule of who responds to alerts.
- **Incident commander:** The person coordinating the response.
- **Severity level:** A classification of an incident's impact.
- **Mitigation:** Reducing user impact, before full resolution.
- **Runbook:** Step-by-step guidance for responding to an alert or task.
- **Game day:** A planned exercise simulating an incident.
