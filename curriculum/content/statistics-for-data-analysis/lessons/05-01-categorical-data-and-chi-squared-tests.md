---
title: Categorical data and chi-squared tests
module: 5
position: 1
minutes: 30
objectives:
  - Build contingency tables
  - Test independence with chi-squared
  - Compare proportions
skills: [statistical-inference]
sources:
  - title: "SciPy: chi2_contingency"
    url: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.chi2_contingency.html
  - title: "pandas: crosstab"
    url: https://pandas.pydata.org/docs/reference/api/pandas.crosstab.html
---

## Why this matters

Many business questions are about categories: does payment method differ by city? Is the return rate different for two suppliers? Do students in different programmes choose different electives? These need **counts and proportions**, organised in tables and tested with methods made for categorical data.

## Contingency tables

A **contingency table** (cross-tabulation) counts combinations of two categorical variables. Look at **row or column percentages**, not just counts: 120 card payments in Moscow and 60 in Perm means nothing until you know how many orders each city had.

## The chi-squared test of independence

H₀: the two variables are independent (the payment mix is the same in every city). The test compares **observed** counts with the counts **expected** if H₀ were true (row total × column total ÷ grand total):

χ² = Σ (observed − expected)² ÷ expected

Large χ² means the table is far from independence. Requirements: independent observations (each order counted once) and expected counts mostly 5 or more; otherwise use **Fisher's exact test** (2×2) or combine categories.

**Cramér's V** (0 to 1) measures the strength of association, since a huge sample makes tiny differences significant.

```python
import numpy as np
import pandas as pd
from scipy import stats

rng = np.random.default_rng(12)
city = rng.choice(["Moscow", "Kazan", "Perm"], size=900, p=[0.5, 0.3, 0.2])
probs = {"Moscow": [0.55, 0.35, 0.10], "Kazan": [0.45, 0.35, 0.20], "Perm": [0.40, 0.35, 0.25]}
method = [rng.choice(["card", "SBP", "cash"], p=probs[c]) for c in city]
df = pd.DataFrame({"city": city, "method": method})

table = pd.crosstab(df.city, df.method)
print(table, "\n")
print((pd.crosstab(df.city, df.method, normalize="index") * 100).round(1), "\n")
chi2, p, dof, expected = stats.chi2_contingency(table)
v = np.sqrt(chi2 / (table.values.sum() * (min(table.shape) - 1)))
print(f"chi² = {chi2:.1f}, df = {dof}, p = {p:.1e}, Cramér's V = {v:.2f}, smallest expected count = {expected.min():.0f}")

# Two proportions: return rates of two suppliers
returns = np.array([[18, 382], [36, 364]])                 # supplier A: 18 of 400 returned; B: 36 of 400
odds_ratio, p_fisher = stats.fisher_exact(returns)
print(f"\nreturn rates: A {18 / 400:.1%}, B {36 / 400:.1%}; Fisher p = {p_fisher:.3f}")
diff = 36 / 400 - 18 / 400
se = np.sqrt(0.045 * 0.955 / 400 + 0.09 * 0.91 / 400)
print(f"difference {diff:.1%}, 95% CI {diff - 1.96 * se:.1%} to {diff + 1.96 * se:.1%}")
```

```text
method  SBP  card  cash
city                   
Kazan    82   126    48
Moscow  171   241    43
Perm     73    66    50 

method   SBP  card  cash
city                    
Kazan   32.0  49.2  18.8
Moscow  37.6  53.0   9.5
Perm    38.6  34.9  26.5 

chi² = 37.7, df = 4, p = 1.3e-07, Cramér's V = 0.14, smallest expected count = 30

return rates: A 4.5%, B 9.0%; Fisher p = 0.016
difference 4.5%, 95% CI 1.0% to 8.0%
```

The row percentages show the story (cash is much more common in Perm and Kazan); the test says it's unlikely to be chance; Cramér's V says the association is modest. For the suppliers, B's return rate is double A's, with a CI for the difference that excludes zero.

## Goodness of fit

`stats.chisquare(observed, expected)` tests whether counts match an expected distribution, for example whether support tickets are evenly spread across weekdays, or whether an A/B split really is 50/50 (a **sample ratio mismatch** check, lesson 5.2).

## Common mistakes

- **Comparing raw counts** across groups of different sizes.
- **Chi-squared with tiny expected counts** (use Fisher or merge categories).
- **Counting the same person several times**, breaking independence.
- **Treating significance as strength** (report Cramér's V or the differences).
- **Running chi-squared on percentages** instead of counts.

## Try it

Of 200 users who saw design A, 24 signed up; of 210 who saw design B, 42 signed up. Test whether sign-up rates differ.

Possible answer: build the 2×2 table [[24, 176], [42, 168]] and run `stats.chi2_contingency` or `stats.fisher_exact`. Rates are 12.0% and 20.0%; the p-value is about 0.03, so the difference is statistically significant at 0.05. Report the 8-point difference with its CI (roughly 1 to 15 points).

## Summary

- Organise categorical data in contingency tables and compare row or column percentages.
- The chi-squared test checks independence by comparing observed with expected counts; use Fisher's exact test for small counts.
- Report effect sizes (Cramér's V, differences in proportions with CIs), and use goodness-of-fit tests to check expected distributions.

## Key terms

- **Contingency table:** Counts of combinations of two categorical variables.
- **Expected count:** The count predicted under independence.
- **Chi-squared test:** A test comparing observed and expected counts.
- **Fisher's exact test:** An exact test for 2×2 tables.
- **Cramér's V:** Strength of association between categorical variables.
