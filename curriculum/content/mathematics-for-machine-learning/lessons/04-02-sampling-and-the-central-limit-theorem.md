---
title: Sampling and the central limit theorem
module: 4
position: 2
minutes: 30
objectives:
  - Explain samples, populations and sampling variability
  - State the central limit theorem and the standard error
  - Build a 95% confidence interval for a mean or an accuracy
  - Use the bootstrap when formulas are hard
skills: [probability-for-ml]
sources:
  - title: "OpenStax: Introductory Statistics, Chapter 7 (The central limit theorem)"
    url: https://openstax.org/books/introductory-statistics-2e/pages/7-introduction
  - title: "OpenStax: Introductory Statistics, Chapter 8 (Confidence intervals)"
    url: https://openstax.org/books/introductory-statistics-2e/pages/8-introduction
---

## Why this matters

Your model scores 87% accuracy on a test set of 200 examples. Is it really better than the old model's 84%? With a different 200 examples, both numbers would change. **Sampling variability** is why: any number computed from a sample is uncertain. The central limit theorem tells you how uncertain, and confidence intervals put that uncertainty into words.

## Samples and populations

- The **population** is everything you care about: all future emails, all customers.
- A **sample** is the part you observe: your test set.
- A **statistic** (mean, accuracy) computed on the sample **estimates** the population value, and varies from sample to sample.

Samples should be **random** and **representative**. A test set of only one month's data, or only one region, may not represent the population at all; no formula fixes a biased sample.

## The central limit theorem

Take many samples of size n from almost any distribution (with finite variance) and compute each sample's mean. The **central limit theorem (CLT)** says:

1. The sample means are approximately **normally distributed**, even if the data isn't, as long as n is reasonably large (often 30 or more is enough).
2. Their average is the population mean μ.
3. Their standard deviation is **σ/√n**, called the **standard error (SE)**.

Let's check with a very non-normal distribution, exponential waiting times (mean 2, standard deviation 2):

```python
import numpy as np

rng = np.random.default_rng(3)
n = 50
means = rng.exponential(scale=2.0, size=(10_000, n)).mean(axis=1)   # 10,000 samples of size 50

print("average of sample means:", round(means.mean(), 3))
print("std of sample means:    ", round(means.std(), 3))
print("predicted SE = 2/sqrt(50):", round(2 / np.sqrt(n), 3))
inside = np.mean(np.abs(means - 2.0) < 2 * 2 / np.sqrt(n))
print("share within 2 SE:", round(inside, 3))
```

Output:

```text
average of sample means: 2.005
std of sample means:     0.283
predicted SE = 2/sqrt(50): 0.283
share within 2 SE: 0.957
```

The sample means centre on 2, spread as predicted, and about 95% fall within 2 standard errors, just as for a normal distribution. Note the √n: to halve the standard error, you need **four times** as much data.

## Confidence intervals

A 95% **confidence interval** for a mean is approximately:

mean ± 1.96 × SE, where SE = s/√n (s is the sample standard deviation)

For an **accuracy** (a proportion p̂ on n test examples), SE = √(p̂(1 − p̂)/n):

```python
import numpy as np

for acc, n in [(0.87, 200), (0.84, 200), (0.87, 5000)]:
    se = np.sqrt(acc * (1 - acc) / n)
    print(f"accuracy {acc} on {n}: 95% CI [{acc - 1.96 * se:.3f}, {acc + 1.96 * se:.3f}]")
```

Output:

```text
accuracy 0.87 on 200: 95% CI [0.823, 0.917]
accuracy 0.84 on 200: 95% CI [0.789, 0.891]
accuracy 0.87 on 5000: 95% CI [0.861, 0.879]
```

With 200 test examples, the intervals for 87% and 84% overlap heavily: the difference may be just luck. With 5,000 examples the interval is much narrower. (Overlap is only a rough check; a proper comparison of two models on the same test set uses a paired test, such as McNemar's test.)

Interpretation: if we repeated the whole procedure many times, about 95% of such intervals would contain the true value. It's **not** "a 95% probability that the true value is in this particular interval" in the strict classical sense, though in practice people often read it that way.

## The bootstrap

When there's no simple formula (a median, an F1 score), use the **bootstrap**: resample your data **with replacement** many times, recompute the statistic each time, and take the middle 95% of the results.

```python
import numpy as np

rng = np.random.default_rng(5)
correct = rng.random(200) < 0.87                    # 1 = prediction correct, 200 test examples
boots = [rng.choice(correct, size=correct.size, replace=True).mean() for _ in range(5000)]
low, high = np.percentile(boots, [2.5, 97.5])
print(f"accuracy {correct.mean():.3f}, bootstrap 95% CI [{low:.3f}, {high:.3f}]")
```

Output:

```text
accuracy 0.880, bootstrap 95% CI [0.835, 0.925]
```

## Common mistakes

- **Reporting a single score without uncertainty**, especially on small test sets.
- **Declaring a winner** from differences smaller than the sampling noise.
- **Assuming more data fixes bias:** a large biased sample is precisely wrong.
- **Testing many models on the same test set** and picking the best: the winner's score is optimistic.

## Try it

1. A model reaches 92% accuracy on 400 test examples. Compute the 95% confidence interval.
2. How many test examples would you need for the standard error of a 90% accuracy to be at most 0.01?

Possible answers: 1. SE = √(0.92·0.08/400) ≈ 0.0136; CI ≈ [0.893, 0.947]. 2. √(0.9·0.1/n) ≤ 0.01 → n ≥ 0.09/0.0001 = 900.

## Summary

- Statistics from samples vary; samples must be random and representative.
- CLT: sample means are approximately normal with standard error σ/√n.
- 95% CI ≈ estimate ± 1.96 SE; for accuracy, SE = √(p(1 − p)/n).
- The bootstrap gives intervals for any statistic by resampling.

## Key terms

- **Population / sample:** All cases of interest / the cases observed.
- **Sampling variability:** Variation of a statistic from sample to sample.
- **Central limit theorem:** Sample means are approximately normal for large n.
- **Standard error:** The standard deviation of a statistic across samples.
- **Confidence interval:** A range that captures the true value in a stated share of repeated studies.
- **Bootstrap:** Estimating uncertainty by resampling the data with replacement.
