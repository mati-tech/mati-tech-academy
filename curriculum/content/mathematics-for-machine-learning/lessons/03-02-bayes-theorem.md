---
title: "Bayes' theorem"
module: 3
position: 2
minutes: 30
objectives:
  - State Bayes' theorem and name its parts
  - Solve diagnostic-test problems and avoid the base-rate fallacy
  - Update beliefs with new evidence
  - Explain how a Naive Bayes classifier uses the theorem
skills: [probability-for-ml]
sources:
  - title: "OpenStax: Introductory Statistics, 3.4 Contingency tables"
    url: https://openstax.org/books/introductory-statistics-2e/pages/3-4-contingency-tables
  - title: "scikit-learn: Naive Bayes"
    url: https://scikit-learn.org/stable/modules/naive_bayes.html
---

## Why this matters

A test for a rare disease is "99% accurate" and comes back positive. How likely is it that you have the disease? Most people, including many doctors in studies, say about 99%. The real answer is often far lower. Bayes' theorem gives the right answer, and the same reasoning powers spam filters, fraud detection and every model that updates beliefs with evidence.

## The theorem

From P(A and B) = P(A | B)·P(B) = P(B | A)·P(A), dividing by P(B):

**P(A | B) = P(B | A) · P(A) / P(B)**

In words, for a hypothesis H and evidence E:

- **P(H)**, the **prior**: how likely H was before the evidence.
- **P(E | H)**, the **likelihood**: how likely the evidence is if H is true.
- **P(E)**: how likely the evidence is overall. Usually computed as P(E | H)·P(H) + P(E | not H)·P(not H).
- **P(H | E)**, the **posterior**: how likely H is after seeing the evidence.

## The diagnostic test

A disease affects 1% of people. The test detects 99% of real cases (**sensitivity**) and gives a false positive for 5% of healthy people (so **specificity** is 95%). You test positive.

- Prior: P(D) = 0.01
- Likelihood: P(+ | D) = 0.99
- P(+) = 0.99·0.01 + 0.05·0.99 = 0.0099 + 0.0495 = 0.0594
- Posterior: P(D | +) = 0.0099 / 0.0594 ≈ **0.167**

Only about 17%. Think of 10,000 people: 100 are sick, and 99 of them test positive; 9,900 are healthy, and 495 of them test positive anyway. Of 594 positives, only 99 are sick. Ignoring the rarity of the disease is called the **base-rate fallacy**.

Check by simulation:

```python
import numpy as np

rng = np.random.default_rng(0)
n = 1_000_000
sick = rng.random(n) < 0.01
positive = np.where(sick, rng.random(n) < 0.99, rng.random(n) < 0.05)
print("P(sick | positive) ≈", round(sick[positive].mean(), 3))
```

Output:

```text
P(sick | positive) ≈ 0.167
```

## Updating again

If you take a second, independent test and it's also positive, the posterior from the first test becomes the new prior:

P(D | ++) = 0.99·0.167 / (0.99·0.167 + 0.05·0.833) ≈ 0.80

Evidence accumulates: each positive result multiplies the odds of disease by 0.99/0.05 = 19.8 (the **likelihood ratio**).

## Naive Bayes classifiers

To classify an email as spam, Naive Bayes computes, for each class, prior × likelihood of the words, assuming words are independent given the class:

P(spam | words) ∝ P(spam) · P(word₁ | spam) · P(word₂ | spam) · …

(∝ means "proportional to": we compare classes, so the shared P(words) doesn't matter.) In practice, it adds log-probabilities to avoid underflow (lesson 1.2). It's fast, needs little data and is a strong baseline for text.

## Common mistakes

- **Ignoring the base rate** (prior).
- **Confusing sensitivity P(+ | D) with P(D | +).**
- **Assuming tests are independent** when they share causes of error (the same lab, the same method).
- **A zero likelihood** for an unseen word wiping out a whole product; Naive Bayes uses smoothing (adding a small count) to prevent this.

## Try it

1. Redo the test calculation for a disease affecting 10% of people. What's P(D | +)?
2. A fraud model flags 2% of legitimate transactions and catches 90% of fraud. Fraud is 0.1% of transactions. What fraction of flagged transactions are fraud?

Possible answers: 1. 0.099 / (0.099 + 0.045) ≈ 0.6875. 2. 0.9·0.001 / (0.9·0.001 + 0.02·0.999) = 0.0009 / 0.02088 ≈ 0.043: only about 4% of flags are real fraud, which is why analysts review alerts and why rare-event detection is hard.

## Summary

- Bayes: posterior = likelihood × prior / evidence.
- For rare conditions, even accurate tests give many false positives: respect the base rate.
- Posteriors become priors for the next piece of evidence.
- Naive Bayes classifies with priors and per-feature likelihoods, assuming independence.

## Key terms

- **Prior:** The probability of a hypothesis before seeing evidence.
- **Likelihood:** The probability of the evidence given a hypothesis.
- **Posterior:** The updated probability after seeing evidence.
- **Base-rate fallacy:** Ignoring how common something is when judging evidence.
- **Sensitivity / specificity:** A test's true positive rate / true negative rate.
