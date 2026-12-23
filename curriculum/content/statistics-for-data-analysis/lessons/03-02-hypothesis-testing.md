---
title: Hypothesis testing
module: 3
position: 2
minutes: 30
objectives:
  - Set up null and alternative hypotheses
  - Interpret p-values and errors
  - Explain statistical power
skills: [statistical-inference]
sources:
  - title: "ASA statement on p-values (2016)"
    url: https://doi.org/10.1080/00031305.2016.1154108
  - title: "Seeing Theory: frequentist inference"
    url: https://seeing-theory.brown.edu/frequentist-inference/index.html
---

## Why this matters

Data is noisy, so differences appear even when nothing has changed. A **hypothesis test** asks whether an observed difference is larger than chance would plausibly produce. It's used in A/B tests, quality control, research papers and anywhere decisions depend on whether an effect is real. It's also widely misunderstood.

## The logic

1. State the **null hypothesis H₀** (no effect: the coin is fair; the new page converts the same) and the **alternative H₁** (there is an effect, in either direction for a two-sided test).
2. Choose a **significance level α** in advance, usually 0.05.
3. Compute a **test statistic** from the data and its **p-value**: the probability, **if H₀ were true**, of a result at least as extreme as the one observed.
4. If p ≤ α, **reject H₀** ("statistically significant"); otherwise **fail to reject** it.

## A test by simulation and by formula

A support team claims at most 10% of tickets are reopened. In a sample of 300 tickets, 42 (14%) were reopened. Is that more than chance?

```python
import numpy as np
from scipy import stats

n, reopened, p0 = 300, 42, 0.10
rng = np.random.default_rng(1)
sims = rng.binomial(n, p0, size=200_000)                       # simulate a world where H0 is true
p_sim = (sims >= reopened).mean()
p_exact = stats.binomtest(reopened, n, p0, alternative="greater").pvalue
print(f"observed {reopened / n:.1%}; one-sided p-value: simulated {p_sim:.4f}, exact {p_exact:.4f}")

# Type I error rate: if H0 is true, how often do we wrongly reject at alpha = 0.05?
false_rejections = np.mean([stats.binomtest(k, n, p0, alternative="greater").pvalue <= 0.05 for k in rng.binomial(n, p0, 2000)])
print(f"false rejection rate when H0 is true: {false_rejections:.3f} (at most 0.05)")

# Power: if the true rate is 14%, how often does a sample of 300 detect it?
for size in [100, 300, 800]:
    detections = np.mean([stats.binomtest(k, size, p0, alternative="greater").pvalue <= 0.05 for k in rng.binomial(size, 0.14, 2000)])
    print(f"power with n = {size}: {detections:.2f}")
```

```text
observed 14.0%; one-sided p-value: simulated 0.0165, exact 0.0166
false rejection rate when H0 is true: 0.032 (at most 0.05)
power with n = 100: 0.33
power with n = 300: 0.65
power with n = 800: 0.96
```

With p ≈ 0.02 we'd reject H₀ at α = 0.05: 14% reopened is unlikely if the true rate were 10%. Simulating a world where H₀ is true is a good way to see what a p-value means.

## Errors and power

| | H₀ true | H₀ false |
|---|---|---|
| **Reject H₀** | Type I error (false positive), probability α | Correct (power) |
| **Don't reject** | Correct | Type II error (false negative), probability β |

**Power** (1 − β) is the chance of detecting a real effect of a given size. It increases with sample size, effect size and α. The simulation shows n = 100 detects a true 14% rate only about a third of the time; n = 800 almost always does. Plan sample size before collecting data (lesson 5.2).

## What p-values do and don't mean

- p is **not** the probability that H₀ is true.
- p is **not** the size or importance of an effect: a tiny effect can be significant with huge n.
- p > 0.05 is **not** proof of no effect, especially with small samples.
- α = 0.05 is a convention; report the actual p-value, the **effect size** and a **confidence interval**.

A CI and a test agree: if the 95% CI excludes the null value, the two-sided test rejects at α = 0.05.

## One- or two-sided

Use a **two-sided** test unless you decided **before seeing data** that only one direction matters and you'd act the same way on a result in the other direction. Switching to one-sided after looking halves the p-value dishonestly.

## Common mistakes

- **Choosing α or the test after seeing results.**
- **"Accepting" H₀** instead of failing to reject it.
- **Equating significance with importance.**
- **Running many tests** and reporting the significant one (lesson 6.2).
- **Ignoring power**, then over-interpreting a lucky significant result from a small study.

## Try it

A coin lands heads 60 times in 100 flips. Test H₀: the coin is fair, two-sided, α = 0.05.

Possible answer: `stats.binomtest(60, 100, 0.5).pvalue` ≈ 0.057, so we don't reject H₀ at 0.05. The data is somewhat suggestive, but 100 flips aren't enough to be confident the coin is biased; more flips would increase power.

## Summary

- A test compares data with what the null hypothesis predicts; the p-value is the chance of results this extreme if H₀ were true.
- Type I errors happen at rate α; power is the chance of detecting a real effect and grows with n and effect size.
- Report p-values with effect sizes and CIs, decide tests in advance, and don't treat p > 0.05 as proof of no effect.

## Key terms

- **Null hypothesis (H₀):** The default claim of no effect.
- **p-value:** Probability of results at least this extreme if H₀ is true.
- **Significance level (α):** The threshold for rejecting H₀.
- **Type I / Type II error:** False positive / false negative.
- **Power:** Probability of detecting a real effect.
- **Two-sided test:** A test for differences in either direction.
