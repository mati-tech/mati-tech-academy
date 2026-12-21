---
title: Research designs
module: 2
position: 1
minutes: 30
objectives:
  - Compare experimental, quasi-experimental, observational and qualitative designs
  - Explain why randomisation matters
  - Choose a design for a question
skills: [research-design-methods]
sources:
  - title: "Wikipedia: Quasi-experiment"
    url: https://en.wikipedia.org/wiki/Quasi-experiment
  - title: "Wikipedia: Randomized controlled trial"
    url: https://en.wikipedia.org/wiki/Randomized_controlled_trial
---

## Why this matters

The design determines what you're allowed to conclude. An observational study can show that two things go together; only certain designs can show that one **causes** the other. Picking the design before collecting data, and matching it to the question, is the single most important methodological decision.

## The main designs

| Design | What you do | Can show causation? | Example |
|---|---|---|---|
| **Randomised experiment (RCT, A/B test)** | Randomly assign units to conditions and compare | Yes, strongest | Half of users get the new checkout at random |
| **Quasi-experiment** | Compare groups or times without random assignment | Sometimes, with care | Compare the city that installed speed cameras with similar cities, before and after |
| **Observational: cross-sectional** | Measure many units at one time | No (association) | Survey of developers' experience and salary |
| **Observational: longitudinal / cohort** | Follow units over time | Stronger association, not proof | Track students' study habits and grades over a year |
| **Case study** | Study one or a few cases in depth | No, but rich explanation | How one company migrated to microservices |
| **Qualitative (interviews, ethnography)** | Explore meanings and processes | No, but explains why and how | Interviews on why engineers resist code review |
| **Design science** | Build an artefact and evaluate it | Depends on the evaluation design | A new scheduler benchmarked against baselines |
| **Simulation / computational** | Model a system and run experiments in software | Within the model | Simulating traffic under new signal timings |

## Why randomisation matters

Suppose students who use an AI tutor get better grades. Maybe the tutor helps, or maybe motivated students both choose the tutor and study more. **Motivation** is a **confounder**. Randomly assigning who gets the tutor makes the groups similar on average in **everything**, measured or not, so a difference in outcomes can be attributed to the tutor.

```python
import random, statistics

random.seed(7)
students = [{"motivation": random.gauss(0, 1)} for _ in range(2000)]
def grade(s, tutor): return 70 + 6 * s["motivation"] + (2 if tutor else 0) + random.gauss(0, 5)   # true effect: +2

# Observational: motivated students choose the tutor more often
obs_t, obs_c = [], []
for s in students:
    uses = random.random() < (0.8 if s["motivation"] > 0 else 0.2)
    (obs_t if uses else obs_c).append(grade(s, uses))

# Randomised: a coin decides
rct_t, rct_c = [], []
for s in students:
    uses = random.random() < 0.5
    (rct_t if uses else rct_c).append(grade(s, uses))

print(f"observational estimate: {statistics.mean(obs_t) - statistics.mean(obs_c):+.1f} points")
print(f"randomised estimate:    {statistics.mean(rct_t) - statistics.mean(rct_c):+.1f} points")
print("true effect:            +2.0 points")
```

```text
observational estimate: +7.8 points
randomised estimate:    +2.1 points
true effect:            +2.0 points
```

The observational comparison wildly overestimates the effect because it mixes the tutor's effect with motivation. Randomisation recovers roughly the true value.

When randomisation is impossible or unethical (you can't randomly assign smoking or city policies), quasi-experimental methods such as **difference-in-differences**, **regression discontinuity** and **matching** try to approximate it, with explicit assumptions.

## Choosing a design

- **What happens / how much?** Descriptive survey or observational data.
- **Is X related to Y?** Observational, ideally longitudinal, with confounders measured.
- **Does X cause Y?** Randomised experiment if possible; otherwise a quasi-experiment.
- **Why / how do people…?** Qualitative interviews or case studies.
- **Can we build something better?** Design science with a fair experimental evaluation.

Practical limits (time, access, ethics, budget) matter as much as ideals. State the design's limits honestly.

## Common mistakes

- **Causal claims from correlational data** ("users who enable dark mode stay longer, so dark mode increases retention").
- **No control group** ("after the change, errors dropped": maybe they'd have dropped anyway).
- **Letting participants choose their condition.**
- **Choosing a design by habit** instead of from the question.

## Try it

A university wants to know whether its new mentoring programme reduces first-year dropout. Propose the strongest feasible design and one weaker alternative.

Possible answer: randomly offer the programme to half of incoming students (or randomise the order of a waiting list), then compare dropout rates. If randomisation isn't allowed, a quasi-experiment comparing dropout before and after introduction against faculties that didn't introduce it (difference-in-differences), stating the assumption that trends would otherwise have been parallel.

## Summary

- Designs range from randomised experiments to observational, case, qualitative, design-science and simulation studies.
- Randomisation balances confounders, so only experiments (and careful quasi-experiments) support causal claims.
- Choose the design from the question, within practical and ethical limits, and state its limits.

## Key terms

- **Randomised controlled trial (RCT):** An experiment with random assignment to conditions.
- **A/B test:** A randomised experiment comparing two versions of a product.
- **Quasi-experiment:** A comparison without random assignment.
- **Confounder:** A variable that affects both the cause and the outcome.
- **Control group:** The group not receiving the intervention.
- **Difference-in-differences:** Comparing changes over time between treated and untreated groups.
