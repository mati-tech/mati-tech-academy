---
title: Random variables, expectation and variance
module: 3
position: 3
minutes: 30
objectives:
  - Describe discrete and continuous random variables
  - Compute expected value, variance and standard deviation
  - Use the rules for expectations of sums and scaled variables
  - Connect expectation to the average loss in ML
skills: [probability-for-ml]
sources:
  - title: "OpenStax: Introductory Statistics, Chapter 4 (Discrete random variables)"
    url: https://openstax.org/books/introductory-statistics-2e/pages/4-introduction
  - title: "Deisenroth, Faisal and Ong: Mathematics for Machine Learning, Chapter 6"
    url: https://mml-book.github.io/
---

## Why this matters

A model's loss on "new data" is really an **expected value**: the average loss over all the data it might see. Variance measures spread: how noisy a feature is, how much a model's predictions jump around, how uncertain an estimate is. These two numbers appear everywhere in ML, from feature scaling to the bias–variance trade-off.

## Random variables

A **random variable** X is a number determined by chance.

- **Discrete:** takes separate values, each with a probability. A die: values 1–6, each with probability 1/6. The list of probabilities is the **probability mass function (PMF)**.
- **Continuous:** takes any value in a range, like a person's height. Probabilities come from areas under a **probability density function (PDF)**: P(170 ≤ height ≤ 180) is the area under the curve between 170 and 180. The probability of exactly one value is 0.

## Expected value

The **expected value** (mean) E[X] is the probability-weighted average:

E[X] = Σ x · P(X = x)

For a die: E[X] = (1 + 2 + 3 + 4 + 5 + 6)/6 = 3.5. You can never roll 3.5, but it's the long-run average.

A game: pay 1 to play; win 5 with probability 0.15, otherwise nothing. Your gain G is 4 with probability 0.15 and −1 with probability 0.85: E[G] = 4·0.15 − 1·0.85 = −0.25. On average you lose 0.25 per game.

Useful rules (they hold even if variables are dependent):

- E[aX + b] = a·E[X] + b
- E[X + Y] = E[X] + E[Y]

## Variance and standard deviation

**Variance** is the expected squared distance from the mean:

Var(X) = E[(X − E[X])²] = E[X²] − (E[X])²

The **standard deviation** σ = √Var(X) is in the same units as X. For the die: E[X²] = (1 + 4 + 9 + 16 + 25 + 36)/6 = 91/6, so Var = 91/6 − 3.5² ≈ 2.917 and σ ≈ 1.708.

Rules:

- Var(aX + b) = a²·Var(X): shifting doesn't change spread; scaling multiplies it by a².
- If X and Y are **independent**, Var(X + Y) = Var(X) + Var(Y).

Check with simulation:

```python
import numpy as np

rng = np.random.default_rng(1)
x = rng.integers(1, 7, size=1_000_000)
print("mean:", round(x.mean(), 3), " variance:", round(x.var(), 3))

two_dice = rng.integers(1, 7, size=1_000_000) + rng.integers(1, 7, size=1_000_000)
print("sum of two dice -> mean:", round(two_dice.mean(), 3), " variance:", round(two_dice.var(), 3))
```

Output:

```text
mean: 3.5  variance: 2.917
sum of two dice -> mean: 6.999  variance: 5.837
```

The sum of two independent dice has mean 3.5 + 3.5 = 7 and variance 2.917 + 2.917 ≈ 5.83, as the rules predict.

## Sample statistics in NumPy

With data instead of a known distribution, you estimate:

- sample mean: `np.mean(x)`;
- sample variance: `np.var(x, ddof=1)` divides by n − 1, which gives an unbiased estimate of the population variance (the default `ddof=0` divides by n);
- `np.std(x, ddof=1)` for the standard deviation.

**Standardising** a feature, z = (x − mean)/std, gives mean 0 and standard deviation 1. That's the feature scaling that helped gradient descent in lesson 2.3.

## Expectation in machine learning

- The training loss is the **average** loss over training examples: an estimate of the expected loss on new data.
- The **bias–variance** trade-off: a model's error on new data can be split into bias² (systematic error), variance (sensitivity to the particular training sample) and irreducible noise.
- Many methods reduce variance by **averaging**: random forests average many trees; averaging n independent estimates divides the variance by n.

## Common mistakes

- **Expecting the expected value to be a possible outcome.**
- **Adding standard deviations** of independent variables: add **variances**, then take the square root.
- **Using Var(X + Y) = Var(X) + Var(Y) for dependent variables** (lesson 4.3 adds the covariance term).
- **Mixing up `ddof=0` and `ddof=1`** for small samples.

## Try it

1. A random variable takes 0 with probability 0.5, 10 with probability 0.3 and 20 with probability 0.2. Compute E[X] and Var(X).
2. X has variance 4. What are Var(3X + 7) and the standard deviation of 3X + 7?

Possible answers: 1. E[X] = 0 + 3 + 4 = 7; E[X²] = 0 + 30 + 80 = 110; Var = 110 − 49 = 61. 2. Var = 9·4 = 36; standard deviation 6.

## Summary

- Random variables are discrete (PMF) or continuous (PDF).
- E[X] is the probability-weighted average; it's linear.
- Var(X) = E[X²] − E[X]²; Var(aX + b) = a²Var(X); variances add for independent variables.
- Training loss estimates expected loss; averaging reduces variance.

## Key terms

- **Random variable:** A numerical outcome of a random process.
- **PMF / PDF:** Probability mass function (discrete) / density function (continuous).
- **Expected value:** The long-run average of a random variable.
- **Variance:** The expected squared deviation from the mean.
- **Standard deviation:** The square root of the variance.
- **Standardisation:** Rescaling to mean 0 and standard deviation 1.
