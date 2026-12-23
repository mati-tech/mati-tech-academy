---
title: Metrics and reporting to leadership
module: 3
position: 3
minutes: 35
objectives:
  - Choose meaningful security metrics
  - Report risk to boards
  - Avoid vanity metrics
skills: [security-governance-policy, security-risk-management]
sources:
  - title: "NIST SP 800-55 Vol. 1: Measurement guide for information security"
    url: https://csrc.nist.gov/pubs/sp/800/55/v1/final
  - title: "NACD: Director's Handbook on Cyber-Risk Oversight"
    url: https://www.nacdonline.org/
  - title: "CIS Controls Assessment Specification"
    url: https://www.cisecurity.org/controls/cis-controls-assessment-specification
---

## Why this matters

Boards are now expected to oversee cyber risk, and regulators (NIS2 in the EU, for example) make management bodies personally responsible. But "we blocked 4 million attacks" tells them nothing about whether the company is safe. Good metrics show whether controls work, whether risk is within appetite, and whether investment is paying off; good reporting translates that into decisions leaders can make.

## Kinds of metrics

| Type | Question | Examples |
|---|---|---|
| **Coverage / control effectiveness (KPIs)** | Are controls in place and working? | % of devices with EDR healthy; % of critical vulnerabilities fixed within SLA; % of accounts with MFA; backups with successful restore test |
| **Risk indicators (KRIs)** | Is risk rising? | Number of high risks outside appetite; critical internet-facing vulnerabilities open > 7 days; privileged accounts not reviewed; suppliers in tier 1 without assessment |
| **Operational** | How is the security team performing? | Mean time to detect and respond; phishing report rate; incidents by severity |
| **Compliance** | Are obligations met? | Audit findings open; policy exceptions expired |

Prefer metrics that are **outcome-oriented** (mean time to remediate) over activity counts (number of scans), have a **target and threshold**, show **trends**, and lead to **action** when they move.

## Computing a few

```python
import numpy as np

rng = np.random.default_rng(12)
# Critical/high vulnerabilities closed this quarter: days from discovery to fix, with SLA by severity
sev = rng.choice(["critical", "high"], 180, p=[0.25, 0.75])
days = np.where(sev == "critical", rng.gamma(2.0, 5.0, 180), rng.gamma(2.5, 9.0, 180)).round()
sla = np.where(sev == "critical", 15, 30)
for s, target in [("critical", 15), ("high", 30)]:
    d = days[sev == s]
    print(f"{s:8}: {len(d):3} fixed, median {np.median(d):4.0f} days, 90th percentile {np.percentile(d, 90):4.0f} days, within SLA {np.mean(d <= target):5.1%}")

kpis = {  # metric: (this quarter, last quarter, target, higher is better)
    "Devices with healthy EDR": (0.962, 0.931, 0.98, True),
    "Accounts with phishing-resistant MFA": (0.71, 0.55, 0.95, True),
    "Backups with restore test in last 90 days": (0.60, 0.80, 1.00, True),
    "Phishing simulation report rate": (0.48, 0.39, 0.60, True),
    "High risks outside appetite": (4, 6, 0, False),
}
print()
for name, (now, prev, target, up) in kpis.items():
    trend = "improving" if (now > prev) == up else "worsening"
    status = "on target" if ((now >= target) if up else (now <= target)) else "below target" if up else "above target"
    fmt = (lambda v: f"{v:.0%}") if isinstance(now, float) else str
    print(f"{name:42} {fmt(now):>5} (was {fmt(prev):>4}, target {fmt(target):>4})  {trend:9} {status}")
```

```text
critical:  56 fixed, median    8 days, 90th percentile   17 days, within SLA 83.9%
high    : 124 fixed, median   18 days, 90th percentile   46 days, within SLA 79.8%

Devices with healthy EDR                     96% (was  93%, target  98%)  improving below target
Accounts with phishing-resistant MFA         71% (was  55%, target  95%)  improving below target
Backups with restore test in last 90 days    60% (was  80%, target 100%)  worsening below target
Phishing simulation report rate              48% (was  39%, target  60%)  improving below target
High risks outside appetite                    4 (was    6, target    0)  improving above target
```

The report's story writes itself: MFA and EDR are improving but not yet on target; restore testing is going backwards and needs attention; four high risks remain outside appetite and need decisions.

## Reporting to the board

- **Lead with risk and decisions**, not technology: "Our top 5 risks, where they stand against appetite, and what we need from you."
- **Business language**: impact on revenue, customers, operations, regulatory exposure; quantitative ranges where available (lesson 2.1).
- **Trends and targets**: a few metrics over 4–6 quarters, with red/amber/green against thresholds.
- **Context**: significant incidents and near misses, peer incidents and threat changes, regulatory developments.
- **Asks**: budget, risk acceptance decisions, policy approvals.
- One or two pages, plus an appendix; a consistent format every quarter.

## Vanity metrics

"Attacks blocked", "emails scanned", "number of policies" and raw vulnerability counts look impressive and tell leaders nothing about risk. They can even mislead: more vulnerabilities found may mean better scanning, not worse security. Ask of every metric: what decision would change if this number moved?

## Common mistakes

- **Dozens of metrics** with no story or thresholds.
- **Activity counts** instead of outcomes.
- **Metrics without targets or owners.**
- **Technical jargon** in board reports.
- **Only good news**, eroding trust when an incident happens.

## Try it

Your CEO asks: "Are we more secure than last year?" What three or four metrics would you use to answer, and why?

Possible answer: (1) number and trend of high risks outside appetite (overall risk position); (2) critical vulnerabilities fixed within SLA, especially on internet-facing systems (exposure to the most common attack path); (3) coverage of key controls (phishing-resistant MFA, EDR, tested backups) against targets (resilience to ransomware and account takeover); (4) incident outcomes: mean time to detect/contain and material incidents (how well we cope when things happen). Present each with last year's value, this year's and the target, and say what remains to be done.

## Summary

- Use control-effectiveness KPIs, risk indicators (KRIs), operational and compliance metrics; prefer outcomes with targets, thresholds and trends.
- Report to leadership in business terms: top risks against appetite, trends, incidents, and the decisions needed.
- Avoid vanity metrics; every metric should inform a decision.

## Key terms

- **KPI:** Key performance indicator.
- **KRI:** Key risk indicator, an early warning of rising risk.
- **SLA (remediation):** The target time to fix issues by severity.
- **Mean time to detect / respond:** Average time to notice / contain incidents.
- **Vanity metric:** A number that looks good but doesn't inform decisions.
