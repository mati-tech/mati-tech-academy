---
title: Prioritisation
module: 3
position: 2
minutes: 35
objectives:
  - Use RICE, Kano and cost of delay
  - Say no well
  - Balance new value, quality and debt
skills: [product-strategy-roadmapping]
sources:
  - title: "Intercom: RICE prioritisation"
    url: https://www.intercom.com/blog/rice-simple-prioritization-for-product-managers/
  - title: "Black Swan Farming: Cost of delay and CD3"
    url: https://blackswanfarming.com/cost-of-delay/
  - title: "Wikipedia: Kano model"
    url: https://en.wikipedia.org/wiki/Kano_model
---

## Why this matters

There are always far more ideas, requests and problems than a team can handle. Prioritisation is where strategy meets reality: every "yes" is a "no" to something else. Frameworks don't make decisions for you, but they make the reasoning visible, reduce the influence of whoever spoke last, and help stakeholders accept decisions they don't like.

## RICE

Intercom's **RICE** score = Reach × Impact × Confidence ÷ Effort:

- **Reach**: how many customers affected per period.
- **Impact**: how much it moves the outcome per customer (for example 3 massive, 2 high, 1 medium, 0.5 low, 0.25 minimal).
- **Confidence**: how sure you are (100% strong evidence, 80% some, 50% a hunch).
- **Effort**: person-months.

## Cost of delay

**Cost of delay** asks how much value you lose per week by not having something. Dividing by duration (**CD3**: cost of delay divided by duration) favours short, valuable items and reveals urgency (a regulatory deadline, a seasonal peak). Doing the high-CD3 items first maximises value delivered over time.

```python
items = [  # name, reach/quarter, impact, confidence, effort (person-months), cost of delay (thousand RUB/week)
    ("Template gallery", 2400, 2, 0.8, 3, 300),
    ("Product import from photos", 1500, 3, 0.5, 5, 350),
    ("Profit per product report", 1800, 2, 0.8, 2, 250),
    ("New tax receipt rules (law from March)", 6000, 1, 1.0, 1.5, 900),
    ("Dark mode", 3000, 0.25, 0.8, 1, 20),
    ("Fix slow dashboard", 5000, 0.5, 1.0, 1, 120),
]
print(f"{'item':40} {'RICE':>6} {'CD3':>6}")
for name, r, i, c, e, cod in items:
    rice = r * i * c / e
    cd3 = cod / (e * 4.3)                       # weeks of effort ≈ person-months x 4.3 (one person)
    print(f"{name:40} {rice:6.0f} {cd3:6.1f}")
print("\nby RICE:", [n for n, *_ in sorted(items, key=lambda x: -x[1] * x[2] * x[3] / x[4])][:3])
print("by CD3: ", [n for n, *_ in sorted(items, key=lambda x: -x[5] / x[4])][:3])
```

```text
item                                       RICE    CD3
Template gallery                           1280   23.3
Product import from photos                  450   16.3
Profit per product report                  1440   29.1
New tax receipt rules (law from March)     4000  139.5
Dark mode                                   600    4.7
Fix slow dashboard                         2500   27.9

by RICE: ['New tax receipt rules (law from March)', 'Fix slow dashboard', 'Profit per product report']
by CD3:  ['New tax receipt rules (law from March)', 'Profit per product report', 'Fix slow dashboard']
```

Both put the legally required tax change first (high reach, certainty and urgency), then differ slightly; the import feature scores lower because of low confidence, which suggests testing its assumptions (lesson 2.3) rather than dropping it. Treat scores as a conversation starter: check them against strategy, dependencies and team capacity.

## Kano

The **Kano model** classifies features by how they affect satisfaction: **basic** (expected; absence causes dissatisfaction: secure login, working payments), **performance** (more is better: speed, number of templates), and **delighters** (unexpected pleasures: automatic product photos from a phone). Basics must be done well before delighters matter; delighters become basics over time.

## Saying no well

Most requests should get "not now". Do it respectfully: show you understood the problem behind the request, explain the reasoning (strategy, data, trade-offs), offer what you can (a workaround, a date for revisiting, a smaller version), and keep a visible list of considered ideas so people see their input wasn't ignored.

## Balancing value, quality and debt

Agree with engineering a share of capacity for quality, technical debt and operations (lesson 2.3 of Technical Leadership), adjusted by evidence such as incident rates, lead time and customer complaints. Treat important quality work as items competing on value: "fixing the slow dashboard" scored well above.

## Common mistakes

- **HiPPO decisions** (highest-paid person's opinion).
- **Precise scores for guesses**, treated as objective truth.
- **Ignoring urgency** (deadlines, seasonality).
- **Delighters before basics.**
- **Saying yes to everything**, so the team spreads thin and finishes nothing.

## Try it

A large customer demands a custom integration worth 10% of annual revenue; it would take the team three months and doesn't fit the strategy. How do you decide?

Possible answer: quantify: revenue at risk (will they leave without it? what's their churn risk?), effort and opportunity cost (what else won't be done in three months, and its value), maintenance cost of a one-off integration, and whether other customers have the same need (could it become a general integration or API that fits the strategy?). Options: build a general API others could use, have a partner or professional services build the integration, offer a smaller workaround, or decline. Decide with leadership, explicitly and with numbers, rather than letting the request jump the queue silently.

## Summary

- RICE (reach, impact, confidence, effort) and cost of delay with CD3 make prioritisation reasoning visible; low confidence suggests testing rather than dropping.
- Kano separates basics, performance features and delighters; do basics well first.
- Say no respectfully with reasons and alternatives, and reserve capacity for quality and debt.

## Key terms

- **RICE:** Reach × impact × confidence ÷ effort.
- **Cost of delay:** Value lost per unit of time by not having something.
- **CD3:** Cost of delay divided by duration.
- **Kano model:** Classification of features by effect on satisfaction.
- **HiPPO:** Highest-paid person's opinion.
