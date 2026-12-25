---
title: Product metrics
module: 4
position: 2
minutes: 40
objectives:
  - Choose a north star and supporting metrics
  - Analyse funnels, retention and cohorts
  - Avoid vanity metrics
skills: [product-metrics-experimentation]
sources:
  - title: "Amplitude: The North Star Playbook"
    url: https://amplitude.com/books/north-star
  - title: "Alistair Croll, Benjamin Yoskovitz: Lean Analytics"
    url: https://leananalyticsbook.com/
  - title: "Google: HEART framework for user-centred metrics"
    url: https://research.google/pubs/measuring-the-user-experience-on-a-large-scale-user-centered-metrics-for-web-applications/
---

## Why this matters

Without metrics, product decisions rest on opinions and anecdotes; with the wrong metrics, teams optimise numbers that don't matter (page views, sign-ups) and harm what does (retention, customer value). A small, well-chosen set of metrics shows whether customers get value, where they struggle, and whether changes help.

## North star and inputs

A **north star metric** captures the core value customers get, in a way that predicts long-term business success: for the shop builder, "number of shops with at least one sale in the past week"; for a music app, "time spent listening"; for a marketplace, "successful transactions". It should reflect customer value (not just revenue), be measurable often, and be influenced by teams' work.

Break it into **input metrics** teams can move: new shops published, share of shops making a first sale within 14 days, weekly active selling shops retained, orders per shop. Add **guardrails** (support contacts, refunds, page load time, complaints).

Google's **HEART** framework offers another lens for user experience: happiness, engagement, adoption, retention and task success, each with goals, signals and metrics.

## Funnels and retention

```python
import numpy as np
import pandas as pd

rng = np.random.default_rng(3)
n = 3000
signup_month = rng.choice(["2026-07", "2026-08", "2026-09", "2026-10"], n)
users = pd.DataFrame({"user": range(n), "cohort": signup_month})
# funnel: signed up -> added product -> published -> first sale
users["added_product"] = rng.random(n) < 0.72
users["published"] = users["added_product"] & (rng.random(n) < np.where(users["cohort"] >= "2026-09", 0.55, 0.40))   # onboarding improved in September
users["first_sale"] = users["published"] & (rng.random(n) < 0.50)
steps = ["added_product", "published", "first_sale"]
print("funnel (all users):")
prev = n
for s in steps:
    count = int(users[s].sum())
    print(f"  {s:14} {count:5}  {count / n:6.1%} of sign-ups, {count / prev:6.1%} of previous step")
    prev = count

# retention by cohort: share of cohort's selling shops still active N months later
rows = []
for cohort, g in users[users["first_sale"]].groupby("cohort"):
    base = len(g)
    months_available = 4 - ["2026-07", "2026-08", "2026-09", "2026-10"].index(cohort)
    alive = np.ones(base, bool)
    row = {"cohort": cohort, "shops": base}
    for m in range(1, months_available):
        alive &= rng.random(base) < (0.80 if cohort >= "2026-09" else 0.70)
        row[f"M{m}"] = f"{alive.mean():.0%}"
    rows.append(row)
print("\nretention of selling shops by sign-up cohort:")
print(pd.DataFrame(rows).fillna("").to_string(index=False))
```

```text
funnel (all users):
  added_product   2141   71.4% of sign-ups,  71.4% of previous step
  published       1013   33.8% of sign-ups,  47.3% of previous step
  first_sale       505   16.8% of sign-ups,  49.9% of previous step

retention of selling shops by sign-up cohort:
 cohort  shops  M1  M2  M3
2026-07    111 68% 48% 34%
2026-08    116 72% 44%    
2026-09    145 81%        
2026-10    133
```

The funnel shows where people drop out (publishing is the biggest leak), and **cohort** tables show whether newer users behave better than older ones, separating real improvement from growth in total numbers. Aggregate "active users" can rise while every cohort retains worse; cohorts reveal it.

## Vanity metrics

**Vanity metrics** look impressive but don't inform decisions: total sign-ups ever, page views, app downloads, raw time on site (could mean confusion). Prefer rates and ratios (conversion, retention), per-cohort views, and metrics tied to customer value. Ask: "If this number doubled, would we know what to do, and would customers be better off?"

## Common mistakes

- **Too many metrics** and no north star.
- **Revenue as the north star**, ignoring customer value that drives it.
- **Cumulative totals** that only go up.
- **No guardrails**, so a metric is improved at others' expense.
- **Metrics without definitions** (what counts as "active"?), so teams disagree.

## Try it

Choose a north star, three input metrics and two guardrails for a language-learning app.

Possible answer: north star: weekly learners who complete at least three lessons (captures real learning engagement). Inputs: share of new users completing their first lesson on day 1 (activation); 4-week retention of new learners by cohort; lessons completed per weekly learner. Guardrails: share of learners reporting lessons too hard/too easy (quality), notification opt-out and uninstall rates (annoyance), and subscription refund requests.

## Summary

- Pick a north star that reflects customer value and predicts business success, with input metrics teams can move and guardrails.
- Use funnels to find where users drop out and cohorts to see whether behaviour is really improving.
- Avoid vanity metrics; define metrics precisely and prefer rates, ratios and cohort views.

## Key terms

- **North star metric:** The single metric capturing core customer value.
- **Input metric:** A metric that drives the north star and teams can influence.
- **Funnel:** Steps users go through, with conversion between them.
- **Cohort:** A group of users who started in the same period.
- **Retention:** The share of users still active after a time.
- **Vanity metric:** A number that looks good but doesn't inform decisions.
