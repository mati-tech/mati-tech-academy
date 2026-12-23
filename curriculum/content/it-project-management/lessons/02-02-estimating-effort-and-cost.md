---
title: Estimating effort and cost
module: 2
position: 2
minutes: 30
objectives:
  - Use analogous, parametric and three-point estimates
  - Calculate PERT estimates
  - Avoid common estimating errors
skills: [project-planning-scheduling]
sources:
  - title: "Steve McConnell: Software Estimation (summary of the cone of uncertainty)"
    url: https://en.wikipedia.org/wiki/Cone_of_Uncertainty
  - title: "Wikipedia: Three-point estimation"
    url: https://en.wikipedia.org/wiki/Three-point_estimation
  - title: "Kahneman and Tversky: planning fallacy"
    url: https://en.wikipedia.org/wiki/Planning_fallacy
---

## Why this matters

Every plan, budget and promise to a client rests on estimates. Estimates are always uncertain; the problem is treating them as certain. Good estimating uses several techniques, expresses uncertainty as ranges, and improves as the project learns more.

## Estimating techniques

| Technique | How | When |
|---|---|---|
| **Analogous** | Compare with a similar past project ("the last store app took 6 months") | Early, little detail; quick but rough |
| **Parametric** | Multiply a measured rate by a quantity (20 hours per integration × 12 integrations) | When reliable historical rates exist |
| **Bottom-up** | Estimate each work package and add up | After the WBS exists; more accurate, more effort |
| **Three-point / PERT** | Optimistic, most likely and pessimistic estimates per task | When uncertainty is significant |
| **Expert judgement and group techniques** | Wideband Delphi, planning poker | To reduce individual bias |

## Three-point estimates and PERT

For each task: optimistic O, most likely M, pessimistic P. The **PERT** (beta) mean and standard deviation are:

E = (O + 4M + P) ÷ 6, σ = (P − O) ÷ 6

For tasks in sequence, add the means; the variances (σ²) add too, assuming independence.

```python
import math, random

tasks = {                       # days: optimistic, most likely, pessimistic
    "Catalogue pages": (8, 12, 20),
    "Cart and checkout": (10, 15, 30),
    "Payment integration": (5, 8, 25),
    "Data migration": (4, 6, 15),
    "UAT and fixes": (6, 10, 20),
}
total_e, total_var = 0, 0
for name, (o, m, p) in tasks.items():
    e, sd = (o + 4 * m + p) / 6, (p - o) / 6
    total_e += e; total_var += sd ** 2
    print(f"{name:20} O {o:2} M {m:2} P {p:2} -> expected {e:5.1f} days, SD {sd:4.1f}")
sd = math.sqrt(total_var)
print(f"\nsum of 'most likely': {sum(m for _, m, _ in tasks.values())} days")
print(f"PERT total {total_e:.1f} days, SD {sd:.1f}; ~85% confidence (E + 1 SD): {total_e + sd:.0f} days")

random.seed(4)                 # Monte Carlo with triangular distributions as a check
sims = sorted(sum(random.triangular(o, p, m) for o, m, p in tasks.values()) for _ in range(20_000))
print(f"simulation: 50% chance within {sims[10_000]:.0f} days, 85% within {sims[17_000]:.0f}, 95% within {sims[19_000]:.0f}")
```

```text
Catalogue pages      O  8 M 12 P 20 -> expected  12.7 days, SD  2.0
Cart and checkout    O 10 M 15 P 30 -> expected  16.7 days, SD  3.3
Payment integration  O  5 M  8 P 25 -> expected  10.3 days, SD  3.3
Data migration       O  4 M  6 P 15 -> expected   7.2 days, SD  1.8
UAT and fixes        O  6 M 10 P 20 -> expected  11.0 days, SD  2.3

sum of 'most likely': 51 days
PERT total 57.8 days, SD 5.9; ~85% confidence (E + 1 SD): 64 days
simulation: 50% chance within 64 days, 85% within 73, 95% within 78
```

The sum of "most likely" estimates (51 days) has well under a 50% chance of being met: pessimistic tails are longer than optimistic ones, so delays add up. The two methods also disagree: PERT puts the 85% point at about 64 days, while the triangular simulation (which gives the pessimistic value more weight) puts it at about 73. That disagreement is itself information. Communicate a **range with confidence levels** ("about 58 days expected; 64–73 days to be 85% sure"), not a single date.

## The cone of uncertainty

Early in a project, estimates can be off by a factor of several (both under and over). As requirements, design and the team's speed become known, the range narrows. Re-estimate at each stage, and commit firmly only when uncertainty has fallen.

## Estimating cost

Cost = effort × rates + equipment, licences, cloud, travel, training, vendor fees. Add:

- **Contingency reserve** for known risks (identified risks with estimated impact), controlled by the PM.
- **Management reserve** for unknown unknowns, controlled by the sponsor.

## Biases and errors

- **Planning fallacy**: people underestimate their own tasks even knowing past tasks overran. Use historical data and outside views.
- **Anchoring**: the first number mentioned ("can it be done in a month?") pulls estimates.
- **Forgetting work**: testing, reviews, meetings, deployment, holidays, sick leave. People are rarely productive on project work for 8 hours a day; plan for about 5–6.
- **Padding everywhere** and hiding it, which destroys trust.
- **Confusing effort with duration**: 40 hours of effort may take two weeks of calendar time.

## Common mistakes

- **Single-point estimates** presented as commitments.
- **Estimates made by managers** instead of the people doing the work.
- **No historical data** collected from past projects.
- **Never re-estimating** as knowledge grows.

## Try it

A data migration task has O = 3, M = 5, P = 14 days. Compute the PERT estimate and SD. What would you tell the sponsor?

Possible answer: E = (3 + 20 + 14) ÷ 6 ≈ 6.2 days; SD = (14 − 3) ÷ 6 ≈ 1.8 days. Tell the sponsor about 6 days is expected, but plan for about 8 to be fairly safe, because messy legacy data could push it towards two weeks; a quick data profiling step would narrow the range.

## Summary

- Combine analogous, parametric, bottom-up and three-point techniques, estimated by the people doing the work.
- PERT and Monte Carlo turn three-point estimates into ranges with confidence levels; summed "most likely" estimates are optimistic.
- Uncertainty narrows over time; include reserves, account for bias and forgotten work, and re-estimate at each stage.

## Key terms

- **Analogous estimate:** Based on similar past work.
- **Parametric estimate:** Rate × quantity.
- **Three-point estimate:** Optimistic, most likely and pessimistic values.
- **PERT:** A weighted three-point formula (O + 4M + P) ÷ 6.
- **Cone of uncertainty:** Estimates narrowing as a project progresses.
- **Contingency reserve:** Budget or time for identified risks.
