---
title: Metrics and reporting
module: 5
position: 3
minutes: 35
objectives:
  - Measure SLA compliance, resolution times and first-contact resolution
  - Use customer satisfaction and experience metrics
  - Avoid harmful metrics
skills: [service-desk-operations]
sources:
  - title: "HDI: Metrics and KPIs for support centres"
    url: https://www.thinkhdi.com/
  - title: "Wikipedia: Goodhart's law"
    url: https://en.wikipedia.org/wiki/Goodhart%27s_law
  - title: "Wikipedia: Net promoter score"
    url: https://en.wikipedia.org/wiki/Net_promoter_score
---

## Why this matters

Metrics tell you whether the desk is improving, where to invest and how to explain value to management. Chosen badly, they push people to game numbers: closing tickets too early, splitting tickets, avoiding hard problems. "When a measure becomes a target, it ceases to be a good measure" (Goodhart's law).

## Core metrics

| Metric | Meaning | Watch out |
|---|---|---|
| Volume by channel, category, service | Demand and trends | Seasonal patterns, new releases |
| First response time | How quickly users hear back | Auto-replies aren't responses |
| Resolution time (median, P90) by priority | Speed of restoring service | Averages hide long tails |
| SLA compliance % | Targets met | Pausing clocks to game it |
| First contact resolution (FCR) | Resolved in the first interaction | Not for issues that need other teams |
| Reopen rate | Quality of resolutions | Rising = rushed closures |
| Reassignment count | Routing quality | Ping-pong |
| Backlog and ageing | Work waiting, oldest tickets | Hidden queues in other teams |
| CSAT | Satisfaction after a ticket (1–5) | Low response rates, biased samples |
| Knowledge link rate, self-service success | Shift-left progress | Deflection that's really abandonment |

## Computing them

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(8)
n = 600
t = pd.DataFrame({
    "priority": rng.choice(["P2", "P3", "P4"], n, p=[0.1, 0.6, 0.3]),
    "channel": rng.choice(["portal", "phone", "chat", "email"], n, p=[0.35, 0.25, 0.25, 0.15]),
    "contacts_to_resolve": rng.choice([1, 2, 3], n, p=[0.62, 0.28, 0.10]),
    "reopened": rng.random(n) < 0.06,
    "csat": rng.choice([np.nan, 1, 2, 3, 4, 5], n, p=[0.7, 0.01, 0.02, 0.04, 0.08, 0.15]),
})
target_h = t["priority"].map({"P2": 8, "P3": 27, "P4": 90})
t["resolve_h"] = (target_h * rng.lognormal(-0.9, 0.7, n)).round(1)
t["sla_met"] = t["resolve_h"] <= target_h

summary = t.groupby("priority").agg(tickets=("sla_met", "size"), sla_met=("sla_met", "mean"),
                                    median_h=("resolve_h", "median"), p90_h=("resolve_h", lambda s: s.quantile(0.9)))
print(summary.round(2), "\n")
print(f"FCR: {(t['contacts_to_resolve'] == 1).mean():.0%} | reopen rate: {t['reopened'].mean():.1%}")
answered = t["csat"].dropna()
print(f"CSAT: {(answered >= 4).mean():.0%} satisfied (4–5) from {len(answered)} responses ({len(answered) / n:.0%} response rate)")
print("FCR by channel:", t.groupby("channel")["contacts_to_resolve"].apply(lambda s: round((s == 1).mean(), 2)).to_dict())
```

```text
          tickets  sla_met  median_h  p90_h
priority                                   
P2             60     0.82       3.4   9.67
P3            378     0.91      11.7  25.93
P4            162     0.89      34.5  95.34 

FCR: 61% | reopen rate: 4.3%
CSAT: 71% satisfied (4–5) from 194 responses (32% response rate)
FCR by channel: {'chat': 0.64, 'email': 0.65, 'phone': 0.59, 'portal': 0.58}
```

Report **medians and P90** for times (a few long tickets distort averages), **response rates** with CSAT, and trends over time rather than single numbers.

## Experience and value

- **CSAT** after tickets; **NPS** or employee experience surveys for overall perception; **XLAs** (experience level agreements) combine operational and experience measures.
- **Lost productivity**: user hours lost to incidents is often a more meaningful number for management than ticket counts.
- **Cost per ticket** by channel and tier supports shift-left investments (self-service password reset typically costs far less than a phone call).

## Using metrics well

- Use metrics for **learning and improvement**, not individual punishment.
- Balance **speed, quality and experience** (fast but reopened isn't good).
- Combine numbers with **qualitative feedback** (comments, call reviews).
- Show trends in a simple monthly report: top 5 categories, SLA by priority, backlog age, CSAT with verbatim comments, improvement actions and their effect.

## Common mistakes

- **Averages only.**
- **Targets on individual handle time**, causing rushed or transferred calls.
- **CSAT from tiny samples** presented as precise.
- **Counting tickets closed** as productivity.
- **Reports without actions.**

## Try it

FCR rose from 55% to 75% in a month, but reopen rate doubled and CSAT fell. What happened, and what would you look at?

Possible answer: agents probably closed tickets at first contact without real resolution (perhaps FCR became a target), so users had to come back. Check reopened tickets by category and agent group, review a sample of closures, compare resolution notes quality, and change the incentive: measure FCR together with reopen rate and CSAT, and coach on confirming resolution before closing.

## Summary

- Track volume, response and resolution times (median, P90), SLA compliance, FCR, reopens, reassignments, backlog and CSAT.
- Report trends with context (response rates, priorities, channels) and link metrics to experience, productivity and cost.
- Balance metrics, avoid individual targets that invite gaming (Goodhart's law), and turn reports into actions.

## Key terms

- **KPI:** Key performance indicator.
- **FCR:** First contact resolution.
- **CSAT:** Customer satisfaction score.
- **XLA:** Experience level agreement.
- **Goodhart's law:** Targets distort the measures they target.
- **P90:** The value below which 90% of observations fall.
