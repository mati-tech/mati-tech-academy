---
title: Risk management
module: 4
position: 1
minutes: 30
objectives:
  - Identify and assess risks
  - Plan risk responses
  - Use expected value and Monte Carlo for risk
skills: [project-control-risk]
sources:
  - title: "PMI: Standard for Risk Management in Portfolios, Programs, and Projects"
    url: https://www.pmi.org/standards/risk-management
  - title: "ISO 31000: Risk management guidelines"
    url: https://www.iso.org/iso-31000-risk-management.html
---

## Why this matters

Every project has uncertainty: a vendor may be late, legacy data may be messier than expected, a key person may leave. Risk management means thinking about these **before** they happen, so you have a plan and a reserve instead of a crisis. It's also how a PM sets realistic expectations with sponsors.

## Risks and issues

- A **risk** is an uncertain event that, if it happens, affects objectives. It can be negative (a threat) or positive (an opportunity).
- An **issue** is a risk that has happened, or a current problem. Issues go to the **issue log** and need action now.

Write risks with cause, event and effect: "Because the payment provider's API documentation is incomplete, integration may take longer than planned, delaying launch by up to 3 weeks."

## The risk process

1. **Identify**: workshops, checklists from past projects, assumption reviews, expert interviews, the WBS, the stakeholder register.
2. **Analyse**: rate **probability** and **impact** (for example 1–5 each); **probability × impact** ranks risks on a heat map. For key risks, estimate impact in days and money.
3. **Plan responses**:
   - Threats: **avoid** (change the plan to remove it), **transfer** (insurance, a fixed-price contract), **mitigate** (reduce probability or impact), **accept** (actively with a reserve, or passively).
   - Opportunities: **exploit**, **share**, **enhance**, accept.
   - Plus **escalate** risks outside the project's authority.
4. **Monitor**: review the **risk register** regularly; track **triggers** (early warning signs); assign an **owner** to each risk.

## Quantifying risk

**Expected monetary value (EMV)** = probability × impact. Summing EMVs of identified risks gives a basis for the **contingency reserve**. **Monte Carlo simulation** shows the range of overall outcomes.

```python
import random

base_days, base_cost = 120, 9_000_000
risks = [   # name, probability, delay in days (min, max), extra cost (min, max), response
    ("Payment API integration slower", 0.40, (5, 20), (300_000, 900_000), "mitigate: start early spike"),
    ("Legacy data quality worse than expected", 0.50, (3, 15), (200_000, 600_000), "mitigate: data profiling in week 2"),
    ("Key developer leaves", 0.10, (10, 30), (500_000, 1_500_000), "mitigate: pair programming, documentation"),
    ("Vendor hosting delay", 0.20, (2, 10), (0, 100_000), "transfer: penalty clause in contract"),
]
print(f"{'risk':42} {'P':>4} {'EMV (cost)':>12}")
for name, p, _, (c1, c2), resp in risks:
    print(f"{name:42} {p:4.0%} {p * (c1 + c2) / 2:12,.0f}   {resp}")
print(f"{'total EMV':42} {'':4} {sum(p * (c1 + c2) / 2 for _, p, _, (c1, c2), _ in risks):12,.0f}")

random.seed(7)
days, costs = [], []
for _ in range(20_000):
    d, c = base_days, base_cost
    for _, p, (d1, d2), (c1, c2), _ in risks:
        if random.random() < p:
            d += random.uniform(d1, d2); c += random.uniform(c1, c2)
    days.append(d); costs.append(c)
days.sort(); costs.sort()
print(f"\nP(no delay at all): {sum(x == base_days for x in days) / len(days):.0%}")
print(f"duration: median {days[10_000]:.0f} days, 80th percentile {days[16_000]:.0f}, 95th {days[19_000]:.0f}")
print(f"cost: median {costs[10_000]:,.0f}, 80th percentile {costs[16_000]:,.0f}")
```

```text
risk                                          P   EMV (cost)
Payment API integration slower              40%      240,000   mitigate: start early spike
Legacy data quality worse than expected     50%      200,000   mitigate: data profiling in week 2
Key developer leaves                        10%      100,000   mitigate: pair programming, documentation
Vendor hosting delay                        20%       10,000   transfer: penalty clause in contract
total EMV                                            550,000

P(no delay at all): 22%
duration: median 131 days, 80th percentile 141, 95th 153
cost: median 9,474,334, 80th percentile 9,935,264
```

The base plan (120 days, 9 million) has only about one chance in five of happening (22% in the simulation). Setting the commitment at the 80th percentile, with the difference held as contingency, is much more honest than promising the base plan.

## Common mistakes

- **Risk registers filled in once** and never reviewed.
- **Vague risks** ("the project might be late") without cause and effect.
- **No owner or response.**
- **Confusing risks with issues.**
- **Ignoring opportunities** and positive risks.

## Try it

Write a risk statement and a response for: "the security team may not approve the new cloud provider in time".

Possible answer: "Because the security assessment of the cloud provider needs documents we don't have yet, approval may come after the planned hosting setup in week 4, delaying all infrastructure work by up to 3 weeks." Response (mitigate): request the provider's certifications and questionnaire this week, book the security review now, and prepare a fallback environment on the current provider. Owner: tech lead. Trigger: no documents received by week 2.

## Summary

- Risks are uncertain future events (threats or opportunities); issues are current problems.
- Identify, analyse by probability and impact, plan responses (avoid, transfer, mitigate, accept, escalate) with owners and triggers, and review regularly.
- Use EMV and Monte Carlo to size reserves and commit to realistic dates and budgets.

## Key terms

- **Risk:** An uncertain event affecting objectives.
- **Issue:** A problem happening now.
- **Risk register:** The list of risks with ratings, owners and responses.
- **Expected monetary value (EMV):** Probability × impact.
- **Risk response:** Avoid, transfer, mitigate, accept (or exploit, share, enhance).
- **Trigger:** An early warning that a risk is about to occur.
