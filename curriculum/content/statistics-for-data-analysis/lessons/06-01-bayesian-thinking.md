---
title: Bayesian thinking
module: 6
position: 1
minutes: 30
objectives:
  - "Update beliefs with Bayes' theorem"
  - Use beta-binomial models for rates
  - Compare Bayesian and frequentist answers
skills: [statistical-inference]
sources:
  - title: "Seeing Theory: Bayesian inference"
    url: https://seeing-theory.brown.edu/bayesian-inference/index.html
  - title: "SciPy: scipy.stats.beta"
    url: https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.beta.html
  - title: "Think Bayes (free book)"
    url: https://allendowney.github.io/ThinkBayes2/
---

## Why this matters

Decision-makers ask "What's the probability that version B is better?" Frequentist tests can't answer that directly; **Bayesian** analysis can. It treats unknown quantities as having probability distributions that are **updated** as evidence arrives, which matches how people naturally reason, and works well with small data and prior knowledge.

## Prior, likelihood, posterior

Bayes' theorem for a parameter θ:

posterior ∝ likelihood × prior

- **Prior**: what you believed about θ before the data (from past experiments, domain knowledge, or a weak "uninformative" prior).
- **Likelihood**: how probable the observed data is for each value of θ.
- **Posterior**: the updated belief, a full distribution you can summarise with a mean and a **credible interval** ("there's a 95% probability θ is between …", given the model and prior).

## The beta-binomial model for rates

For conversion rates and other proportions, a **Beta(a, b)** prior plus binomial data gives a **Beta(a + successes, b + failures)** posterior. Beta(1, 1) is flat (all rates equally likely).

```python
import numpy as np
from scipy import stats

# A new landing page: 9 sign-ups from 120 visitors. Past pages converted around 5% (Beta(5, 95) prior).
for label, a0, b0 in [("flat prior Beta(1,1)", 1, 1), ("informed prior Beta(5,95)", 5, 95)]:
    post = stats.beta(a0 + 9, b0 + 111)
    lo, hi = post.ppf([0.025, 0.975])
    print(f"{label:26} posterior mean {post.mean():.1%}, 95% credible interval {lo:.1%} to {hi:.1%}, P(rate > 5%) {post.sf(0.05):.0%}")

# Bayesian A/B test: P(B beats A)
rng = np.random.default_rng(5)
a_conv, a_n, b_conv, b_n = 120, 3000, 150, 3000
draws_a = rng.beta(1 + a_conv, 1 + a_n - a_conv, 100_000)
draws_b = rng.beta(1 + b_conv, 1 + b_n - b_conv, 100_000)
lift = (draws_b - draws_a) / draws_a
print(f"\nA {a_conv / a_n:.1%}, B {b_conv / b_n:.1%}: P(B > A) = {(draws_b > draws_a).mean():.1%}, "
      f"expected lift {lift.mean():.1%}, P(lift > 10%) = {(lift > 0.10).mean():.0%}")
print(f"frequentist two-proportion test p = {stats.chi2_contingency([[a_conv, a_n - a_conv], [b_conv, b_n - b_conv]], correction=False)[1]:.3f}")
```

```text
flat prior Beta(1,1)       posterior mean 8.2%, 95% credible interval 4.0% to 13.7%, P(rate > 5%) 92%
informed prior Beta(5,95)  posterior mean 6.4%, 95% credible interval 3.5% to 9.9%, P(rate > 5%) 79%

A 4.0%, B 5.0%: P(B > A) = 96.8%, expected lift 25.8%, P(lift > 10%) = 85%
frequentist two-proportion test p = 0.062
```

With only 120 visitors the prior matters: the informed prior pulls the estimate towards the historical 5%. With lots of data, posteriors from different reasonable priors converge. In the A/B test, the Bayesian result reads directly as "about a 97% chance B is better, with an expected lift of about 25%", while the frequentist p-value (about 0.06) answers a different question. Both use the same data and often lead to similar decisions.

## Bayesian and frequentist views

| | Frequentist | Bayesian |
|---|---|---|
| Probability means | Long-run frequency | Degree of belief |
| Parameters | Fixed, unknown | Have distributions |
| Main outputs | p-values, confidence intervals | Posteriors, credible intervals, P(hypothesis) |
| Prior knowledge | Not formally used | Built in via the prior |
| Typical tools | SciPy tests, statsmodels | Conjugate models, PyMC, Stan |

## Using Bayesian methods well

- Choose and **report** priors; check that conclusions don't depend wildly on reasonable alternatives (sensitivity analysis).
- Decide with **expected loss** or thresholds agreed in advance (ship if P(B > A) > 95% and the expected lift exceeds the cost).
- Bayesian methods don't remove the problems of bad data, bias or confounding.
- For complex models, use probabilistic programming (PyMC, Stan, NumPyro).

## Common mistakes

- **Hiding a strong prior** that drives the result.
- **Treating a credible interval as immune to bias** in the data.
- **"Peeking is fine with Bayes"** without agreed decision rules (it's less of a problem, but stopping rules still affect decisions).
- **Confusing P(B > A) with the size of the improvement.**

## Try it

A new feature is used by 3 of 10 beta testers. Using a flat Beta(1, 1) prior, what's the posterior and the probability that the true adoption rate exceeds 20%?

Possible answer: posterior Beta(1 + 3, 1 + 7) = Beta(4, 8); `stats.beta(4, 8).sf(0.2)` ≈ 0.84. So there's about an 84% probability the adoption rate is above 20%, but the 95% credible interval is wide (about 11% to 61%) because 10 users is very little data.

## Summary

- Bayesian analysis updates a prior with the likelihood of the data to get a posterior distribution.
- The beta-binomial model handles rates simply, giving credible intervals and probabilities such as P(B > A).
- Report priors, check sensitivity, decide with agreed rules, and remember that priors don't fix bad data.

## Key terms

- **Prior:** Belief about a parameter before seeing the data.
- **Posterior:** Updated belief after seeing the data.
- **Likelihood:** Probability of the data for each parameter value.
- **Credible interval:** An interval containing the parameter with a stated posterior probability.
- **Conjugate prior:** A prior giving a posterior of the same family (beta for binomial).
