---
title: Correlation
module: 4
position: 1
minutes: 30
objectives:
  - Compute and interpret Pearson and Spearman correlation
  - Recognise misleading correlations
  - Distinguish correlation from causation
skills: [regression-modelling]
sources:
  - title: "Tyler Vigen: Spurious correlations"
    url: https://www.tylervigen.com/spurious-correlations
  - title: "SciPy: pearsonr and spearmanr"
    url: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.pearsonr.html
---

## Why this matters

"Do customers who use the app spend more?" "Is temperature related to ice cream sales?" Correlation measures how two numeric variables move together. It's quick, useful for exploration, and one of the most misinterpreted numbers in analysis.

## Pearson and Spearman

- **Pearson's r** measures the strength of a **linear** relationship, from −1 (perfect negative line) through 0 (no linear relationship) to +1 (perfect positive line). Sensitive to outliers.
- **Spearman's ρ** is Pearson's r on the **ranks**: it measures any **monotonic** relationship (always increasing or decreasing) and is robust to outliers.

Rough guide for |r|: 0.1 weak, 0.3 moderate, 0.5 strong. But context matters, and r² (the share of variance "explained" by a linear fit) shows that r = 0.3 explains only 9%.

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(2)
temp = rng.uniform(5, 32, 60)
sales = 40 + 6 * temp + rng.normal(0, 25, 60)
r, p = stats.pearsonr(temp, sales)
print(f"temperature vs ice cream sales: r = {r:.2f}, r² = {r**2:.2f}, p = {p:.1e}")

x = np.linspace(1, 10, 50)
curve = np.exp(x / 2) + rng.normal(0, 1, 50)                      # monotonic but not linear
print(f"exponential trend: Pearson {stats.pearsonr(x, curve)[0]:.2f}, Spearman {stats.spearmanr(x, curve)[0]:.2f}")

u = np.linspace(-3, 3, 60)
print(f"U-shape: Pearson {stats.pearsonr(u, u**2)[0]:.2f} (strong relationship, zero correlation)")

noise = np.random.default_rng(3)
a, b = noise.normal(0, 1, 30), noise.normal(0, 1, 30)
print(f"unrelated data: r = {stats.pearsonr(a, b)[0]:.2f}; with one extreme point added: r = {stats.pearsonr(np.append(a, 12), np.append(b, 12))[0]:.2f}")
```

```text
temperature vs ice cream sales: r = 0.86, r² = 0.74, p = 8.4e-19
exponential trend: Pearson 0.87, Spearman 1.00
U-shape: Pearson 0.00 (strong relationship, zero correlation)
unrelated data: r = 0.01; with one extreme point added: r = 0.81
```

A single extreme point manufactures a "strong" correlation from noise, and a perfect U-shaped relationship has a correlation of zero. Always **plot a scatter plot** before trusting r.

## Correlation is not causation

A correlation between X and Y can come from:

- X causing Y,
- **reverse causation** (Y causes X),
- a **confounder** causing both (summer heat drives both ice cream sales and drownings),
- **chance**, especially when you test many pairs (spurious correlations like cheese consumption and deaths by bedsheet tangling),
- **selection effects** (looking only at a filtered group).

To claim causation you need an experiment, or careful causal methods with explicit assumptions.

## Other pitfalls

- **Restricted range**: within a narrow range (only top students), correlations look weaker.
- **Aggregation**: correlations between group averages (cities, countries) are often much stronger than between individuals (the ecological fallacy).
- **Time series**: two trending series (both rising over years) correlate strongly even if unrelated; correlate changes instead.

## Common mistakes

- **Not plotting the data.**
- **Pearson on curved or outlier-heavy data** (use Spearman, or model the curve).
- **Causal language** ("using the app increases spending").
- **Scanning hundreds of pairs** and reporting the strongest.
- **Correlating trends over time** without differencing.

## Try it

A dataset shows r = 0.62 between the number of support tickets a customer opens and their annual spending. Give three explanations other than "tickets make customers spend".

Possible answer: confounding by customer size (bigger customers spend more and have more users who open tickets); reverse causation (customers who spend more use more features and so hit more issues); selection (only customers who stayed a full year are included). A plot might also reveal a few very large customers driving the correlation.

## Summary

- Pearson's r measures linear association; Spearman's ρ measures monotonic association and resists outliers.
- Plot first: outliers can create correlations, and non-linear relationships can hide them.
- Correlation can come from causation, reverse causation, confounding, chance or selection; causal claims need stronger designs.

## Key terms

- **Correlation coefficient:** A number from −1 to 1 measuring association.
- **Pearson's r:** Linear correlation.
- **Spearman's ρ:** Rank (monotonic) correlation.
- **r²:** Share of variance explained by a linear relationship.
- **Spurious correlation:** An association with no meaningful link.
- **Ecological fallacy:** Inferring individual relationships from group-level data.
