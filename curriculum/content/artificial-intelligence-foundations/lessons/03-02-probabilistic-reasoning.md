---
title: Probabilistic reasoning
module: 3
position: 2
minutes: 40
objectives:
  - Reason with probability and Bayes' rule
  - Avoid base-rate mistakes
  - Update beliefs with evidence
skills: [ai-search-reasoning]
sources:
  - title: "Russell and Norvig: AIMA, chapter 12 (quantifying uncertainty)"
    url: https://aima.cs.berkeley.edu/
  - title: "Gigerenzer and Hoffrage: How to improve Bayesian reasoning without instruction (Psychological Review, 1995)"
    url: https://doi.org/10.1037/0033-295X.102.4.684
  - title: "Blitzstein and Hwang: Introduction to Probability (free online)"
    url: https://projects.iq.harvard.edu/stat110/home
---

## Why this matters

Real agents rarely know things for certain: sensors are noisy, tests have errors, the future is uncertain. Logic alone can't say "probably". **Probability theory** is the standard way for AI systems (and people) to reason under uncertainty: spam filters, medical decision support, fraud detection, robot localisation and speech recognition all rest on it. Getting it wrong is easy: even experts routinely misjudge how much a positive test result means.

## The essentials

- **Probability** P(A) between 0 and 1; **conditional probability** P(A | B) = P(A ∧ B) / P(B).
- **Product rule**: P(A ∧ B) = P(A | B) P(B).
- **Independence**: P(A | B) = P(A).
- **Bayes' rule**: P(H | E) = P(E | H) P(H) / P(E), turning "how likely is the evidence if the hypothesis is true" into "how likely is the hypothesis given the evidence".
- **Prior** P(H), **likelihood** P(E | H), **posterior** P(H | E).

## Base rates

A screening test for a disease that affects 1 in 200 people has 95% sensitivity (it detects 95% of sick people) and 97% specificity (3% false positives). If someone tests positive, how likely are they to have the disease? The example computes it with Bayes' rule, checks it by simulating a million people, and shows what a second, independent positive test does:

```python
import numpy as np
prior, sens, spec = 1 / 200, 0.95, 0.97
def posterior(p, sens=sens, spec=spec):
    return sens * p / (sens * p + (1 - spec) * (1 - p))
p1 = posterior(prior)
print(f"P(disease | one positive test) = {p1:.1%}")
rng = np.random.default_rng(0); n = 1_000_000
sick = rng.random(n) < prior
positive = np.where(sick, rng.random(n) < sens, rng.random(n) < 1 - spec)
print(f"simulation of {n:,} people: {positive.sum():,} positives, of whom {sick[positive].mean():.1%} are sick "
      f"({sick[positive].sum():,} true vs {(~sick & positive).sum():,} false positives)")
p2 = posterior(p1)
print(f"after a second independent positive test: {p2:.1%}")
for base in (1 / 1000, 1 / 200, 1 / 20, 1 / 3):
    print(f"  if the prior were {base:6.1%}: one positive test gives {posterior(base):5.1%}")
```

```text
P(disease | one positive test) = 13.7%
simulation of 1,000,000 people: 34,184 positives, of whom 13.9% are sick (4,750 true vs 29,434 false positives)
after a second independent positive test: 83.4%
  if the prior were   0.1%: one positive test gives  3.1%
  if the prior were   0.5%: one positive test gives 13.7%
  if the prior were   5.0%: one positive test gives 62.5%
  if the prior were  33.3%: one positive test gives 94.1%
```

Only about 14% of people with a positive result are actually sick, because the disease is rare: the 3% of false positives among the many healthy people outnumber the true positives. The simulation confirms the calculation. A second independent test raises the probability sharply (the first posterior becomes the new prior), and the same test means very different things in different populations. Ignoring the prior, the **base-rate fallacy**, leads to wrong decisions in medicine, security screening and fraud detection, and to over-trusting any AI classifier's alarms when the event is rare.

## Updating beliefs

Bayesian updating is sequential: today's posterior is tomorrow's prior. With independent pieces of evidence, posterior odds multiply by each **likelihood ratio** P(E | H) / P(E | ¬H). Naive Bayes classifiers (lesson 1.1's spam filter) do exactly this under the assumption that features are independent given the class: often false, yet surprisingly effective.

## Common mistakes

- **Confusing P(E | H) with P(H | E)** (the prosecutor's fallacy).
- **Ignoring base rates.**
- **Treating dependent evidence as independent** (two tests that make the same mistakes).
- **Reporting accuracy for rare events** instead of precision and recall.
- **Overconfident probabilities** that aren't calibrated against outcomes.

## Try it

A fraud-detection model flags 2% of legitimate transactions and catches 90% of frauds; 1 in 1,000 transactions is fraud. Of 100,000 transactions, how many alerts are there, and what fraction are real fraud?

Possible answer: 100 frauds, of which 90 are flagged; 99,900 legitimate, of which 2% = 1,998 are flagged; 2,088 alerts in total, of which 90 / 2,088 ≈ 4.3% are real fraud. Investigators would mostly see false alarms, so the team should raise the threshold, add more evidence (a second model or rules) before alerting, or prioritise alerts by score.

## Summary

- Probability quantifies uncertainty; Bayes' rule turns likelihoods and priors into posteriors.
- Base rates matter: rare events produce mostly false positives even with accurate tests.
- Beliefs update sequentially with evidence; check independence assumptions and calibration.

## Key terms

- **Conditional probability:** The probability of an event given another.
- **Bayes' rule:** P(H | E) = P(E | H) P(H) / P(E).
- **Prior / posterior:** Belief before / after seeing evidence.
- **Base-rate fallacy:** Ignoring how common something is when interpreting evidence.
- **Likelihood ratio:** How much more likely evidence is under one hypothesis than another.
