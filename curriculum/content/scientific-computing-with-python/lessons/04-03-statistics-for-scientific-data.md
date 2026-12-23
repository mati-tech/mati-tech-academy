---
title: Statistics for scientific data
module: 4
position: 3
minutes: 40
objectives:
  - Use probability distributions in SciPy
  - Run and interpret hypothesis tests
  - Report uncertainty with confidence intervals and bootstrapping
skills: [reproducible-scientific-computing]
sources:
  - title: "SciPy: statistical functions (scipy.stats)"
    url: https://docs.scipy.org/doc/scipy/reference/stats.html
  - title: "American Statistical Association: statement on p-values (2016)"
    url: https://www.tandfonline.com/doi/full/10.1080/00031305.2016.1154108
  - title: "Efron and Tibshirani: An Introduction to the Bootstrap"
    url: https://www.routledge.com/An-Introduction-to-the-Bootstrap/Efron-Tibshirani/p/book/9780412042317
---

## Why this matters

Every measurement varies, and every experiment is a sample. Statistics turns "the new alloy looks stronger" into "the new alloy is 4.2 ± 1.5% stronger (95% confidence interval), and a difference this large would be unlikely if there were no real effect". Without it, researchers mistake noise for discoveries, and the replication crisis in several sciences showed how costly that is. SciPy gives you distributions, tests and resampling tools; the hard part is using them honestly.

## Distributions

`scipy.stats` distributions share one interface: `pdf`/`pmf`, `cdf`, `ppf` (inverse CDF), `rvs` (samples), `fit`, and `mean`/`std`/`interval`:

```python
from scipy import stats

n = stats.norm(loc=50, scale=4)                       # e.g. tensile strength in MPa
print(f"P(strength < 42 MPa) = {n.cdf(42):.4f}   95% of parts between {n.interval(0.95)[0]:.1f} and {n.interval(0.95)[1]:.1f} MPa")
print(f"1st percentile (design allowable): {n.ppf(0.01):.2f} MPa")

p = stats.poisson(mu=3.2)                             # radioactive counts per second
print(f"P(no counts in a second) = {p.pmf(0):.4f}, P(8 or more) = {p.sf(7):.4f}")

w = stats.weibull_min(c=2.1, scale=1200)               # component lifetimes in hours
print(f"median life {w.median():.0f} h, P(fails before 500 h) = {w.cdf(500):.3f}")

data = stats.lognorm(s=0.5, scale=20).rvs(size=500, random_state=1)
s_fit, loc_fit, scale_fit = stats.lognorm.fit(data, floc=0)
print(f"fitted lognormal: s = {s_fit:.3f} (true 0.5), scale = {scale_fit:.2f} (true 20)")
```

```text
P(strength < 42 MPa) = 0.0228   95% of parts between 42.2 and 57.8 MPa
1st percentile (design allowable): 40.69 MPa
P(no counts in a second) = 0.0408, P(8 or more) = 0.0168
median life 1008 h, P(fails before 500 h) = 0.147
fitted lognormal: s = 0.494 (true 0.5), scale = 20.54 (true 20)
```

## Hypothesis tests

Two batches of a material, strength measured on 12 samples each. Is the new process stronger?

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(42)
old = rng.normal(50.0, 3.0, 12)
new = rng.normal(52.5, 3.0, 12)

t, p = stats.ttest_ind(new, old, equal_var=False)          # Welch's t-test (doesn't assume equal variances)
diff = new.mean() - old.mean()
se = np.sqrt(new.var(ddof=1) / 12 + old.var(ddof=1) / 12)
dof = se**4 / ((new.var(ddof=1) / 12) ** 2 / 11 + (old.var(ddof=1) / 12) ** 2 / 11)
ci = stats.t.interval(0.95, dof, loc=diff, scale=se)
print(f"mean difference {diff:.2f} MPa, 95% CI [{ci[0]:.2f}, {ci[1]:.2f}], t = {t:.2f}, p = {p:.4f}")
print(f"effect size (Cohen's d): {diff / np.sqrt((new.var(ddof=1) + old.var(ddof=1)) / 2):.2f}")

u, p_mw = stats.mannwhitneyu(new, old, alternative="two-sided")    # non-parametric alternative
print(f"Mann-Whitney U p = {p_mw:.4f}")
print(f"normality check (Shapiro-Wilk) p-values: old {stats.shapiro(old).pvalue:.2f}, new {stats.shapiro(new).pvalue:.2f}")
```

```text
mean difference 3.24 MPa, 95% CI [1.06, 5.41], t = 3.09, p = 0.0056
effect size (Cohen's d): 1.26
Mann-Whitney U p = 0.0166
normality check (Shapiro-Wilk) p-values: old 0.30, new 0.62
```

How to read it: the **p-value** is the probability of a difference at least this large *if there were no real effect*; it is not the probability that the hypothesis is true. Report the **effect size and confidence interval** alongside it: they say how big the effect is and how precisely it's known. Decide the test and the significance level **before** looking at the data.

## The multiple comparisons trap

Test enough things and some will look significant by chance:

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(0)
pvals = np.array([stats.ttest_ind(rng.normal(0, 1, 20), rng.normal(0, 1, 20)).pvalue for _ in range(100)])  # no real effects at all
print("'significant' at p < 0.05 with no real effect:", int((pvals < 0.05).sum()), "of 100")
print("after Bonferroni correction (p < 0.05/100):", int((pvals < 0.05 / 100).sum()))
reject = stats.false_discovery_control(pvals) < 0.05                  # Benjamini-Hochberg adjusted p-values
print("after Benjamini-Hochberg FDR control:", int(reject.sum()))
```

```text
'significant' at p < 0.05 with no real effect: 4 of 100
after Bonferroni correction (p < 0.05/100): 0
after Benjamini-Hochberg FDR control: 0
```

When you test many hypotheses (genes, sensors, conditions), correct for it, and report how many tests you ran.

## Bootstrapping

When a formula for the uncertainty doesn't exist or its assumptions fail, **resample** the data with replacement many times and look at the spread of the statistic:

```python
import numpy as np
from scipy import stats

rng = np.random.default_rng(3)
repair_times = rng.lognormal(mean=1.0, sigma=0.9, size=40)          # skewed data, hours
res = stats.bootstrap((repair_times,), np.median, confidence_level=0.95, n_resamples=10_000, random_state=rng)
print(f"median repair time {np.median(repair_times):.2f} h, 95% bootstrap CI [{res.confidence_interval.low:.2f}, {res.confidence_interval.high:.2f}] h")
ratio = lambda x: np.percentile(x, 90) / np.median(x)
res2 = stats.bootstrap((repair_times,), ratio, n_resamples=10_000, random_state=rng)
print(f"P90/median ratio {ratio(repair_times):.2f}, 95% CI [{res2.confidence_interval.low:.2f}, {res2.confidence_interval.high:.2f}]")
```

```text
median repair time 2.22 h, 95% bootstrap CI [2.03, 3.65] h
P90/median ratio 3.25, 95% CI [2.25, 9.07]
```

## Common mistakes

- **Treating p < 0.05 as proof** and p > 0.05 as proof of no effect.
- **No effect sizes or intervals.**
- **Many tests without correction**, or choosing the analysis after seeing the data ("p-hacking").
- **Assuming normality** for skewed data with small samples (use non-parametric tests, transformations or the bootstrap).
- **Confusing standard deviation (spread of data) with standard error** (uncertainty of a mean).

## Try it

A sensor upgrade is claimed to reduce measurement error. You have 30 paired measurements of the same samples with the old and new sensor against a reference. How do you analyse it?

Possible answer: because measurements are paired (same samples), compute the per-sample absolute errors for both sensors and analyse the differences: a paired t-test (`stats.ttest_rel`) if differences look roughly normal, or the Wilcoxon signed-rank test (`stats.wilcoxon`) if not; report the mean (or median) reduction in error with a 95% confidence interval (t-based or bootstrap) and an effect size; decide the test beforehand and check for outliers and whether improvement depends on the measurement range.

## Summary

- `scipy.stats` distributions share pdf/cdf/ppf/rvs/fit methods for modelling data and computing probabilities and percentiles.
- Use appropriate tests (Welch's t, Mann–Whitney, paired tests), interpret p-values correctly, and always report effect sizes and confidence intervals.
- Correct for multiple comparisons (Bonferroni, Benjamini–Hochberg) and use the bootstrap for uncertainties without simple formulas.

## Key terms

- **Probability distribution:** A model of how a random quantity varies.
- **p-value:** Probability of data at least this extreme if the null hypothesis were true.
- **Confidence interval:** A range that would contain the true value in a stated share of repeated experiments.
- **Effect size:** How large a difference or relationship is.
- **Multiple comparisons:** Inflated false positives from many tests.
- **Bootstrap:** Estimating uncertainty by resampling the data.
