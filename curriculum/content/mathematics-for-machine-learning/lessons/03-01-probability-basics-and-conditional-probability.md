---
title: Probability basics and conditional probability
module: 3
position: 1
minutes: 30
objectives:
  - Use sample spaces, events and the basic rules of probability
  - Compute joint and conditional probabilities from a table
  - Decide whether two events are independent
  - Estimate probabilities by simulation
skills: [probability-for-ml]
sources:
  - title: "OpenStax: Introductory Statistics, Chapter 3 (Probability topics)"
    url: https://openstax.org/books/introductory-statistics-2e/pages/3-introduction
  - title: "NumPy: Random generator"
    url: https://numpy.org/doc/stable/reference/random/generator.html
---

## Why this matters

Machine learning is about uncertainty: Will this customer leave? Is this email spam? How sure is the model? Probability is the language for that. Classifiers output probabilities, and almost every useful question is **conditional**: the probability of spam **given** these words, of a disease **given** a positive test.

## The basics

- A **sample space** is the set of all possible outcomes: a die gives {1, 2, 3, 4, 5, 6}.
- An **event** is a set of outcomes: "even" = {2, 4, 6}.
- A **probability** P(A) is a number from 0 (impossible) to 1 (certain). For equally likely outcomes, P(A) = (outcomes in A) / (all outcomes), so P(even) = 3/6 = 0.5.

Rules:

| Rule | Formula |
| --- | --- |
| Complement | P(not A) = 1 − P(A) |
| Addition (either) | P(A or B) = P(A) + P(B) − P(A and B) |
| Multiplication (both) | P(A and B) = P(A) · P(B given A) |

## Conditional probability

**P(A | B)**, read "the probability of A given B", is the probability of A when we already know B happened:

P(A | B) = P(A and B) / P(B)

We restrict attention to the cases where B is true, and ask how often A is also true.

Example: 1,000 emails, classified by whether they contain the word "winner":

| | Contains "winner" | No "winner" | Total |
| --- | --- | --- | --- |
| Spam | 120 | 180 | 300 |
| Not spam | 20 | 680 | 700 |
| Total | 140 | 860 | 1,000 |

- P(spam) = 300/1000 = 0.30
- P(spam and "winner") = 120/1000 = 0.12
- P(spam | "winner") = 120/140 ≈ 0.857
- P("winner" | spam) = 120/300 = 0.40

Note that P(spam | "winner") and P("winner" | spam) are **different**. Confusing them is one of the most common mistakes in probability (lesson 3.2 shows how to turn one into the other).

## Independence

Events A and B are **independent** if knowing one doesn't change the probability of the other: P(A | B) = P(A), or equivalently P(A and B) = P(A) · P(B). Two coin flips are independent. "Spam" and "contains winner" are not: 0.857 ≠ 0.30.

Many models assume independence to keep things simple; Naive Bayes, for example, assumes words are independent given the class. The assumption is usually false, but the model often still works well.

## Estimating by simulation

When maths gets hard, simulate. Probability of at least one six in four rolls of a die:

```python
import numpy as np

rng = np.random.default_rng(42)
rolls = rng.integers(1, 7, size=(100_000, 4))      # 100,000 experiments of 4 rolls
at_least_one_six = (rolls == 6).any(axis=1)
print("simulated:", at_least_one_six.mean())
print("exact:    ", 1 - (5 / 6) ** 4)
```

Output:

```text
simulated: 0.5157
exact:     0.5177469135802468
```

The exact answer uses the complement: P(no six in four rolls) = (5/6)⁴, because the rolls are independent. With 100,000 experiments the simulation is close; with more, it gets closer. Fixing the seed (`default_rng(42)`) makes results reproducible.

## Common mistakes

- **Confusing P(A | B) with P(B | A).**
- **Adding probabilities of overlapping events** without subtracting the overlap.
- **Assuming independence** where it doesn't hold (for example, rainy days in a row).
- **Trusting small simulations:** 100 trials can be far off.

## Try it

Using the email table:

1. What is P(not spam | no "winner")?
2. What is P(spam or "winner")?
3. Simulate the probability of getting exactly two heads in three fair coin flips, and compare with the exact value 3/8.

Possible answers: 1. 680/860 ≈ 0.791. 2. P(spam) + P("winner") − P(both) = 0.30 + 0.14 − 0.12 = 0.32. 3. `flips = rng.integers(0, 2, size=(100_000, 3)); (flips.sum(axis=1) == 2).mean()` gives about 0.375.

## Summary

- Probabilities are between 0 and 1; use the complement, addition and multiplication rules.
- P(A | B) = P(A and B) / P(B); P(A | B) is not P(B | A).
- Independence means P(A and B) = P(A)·P(B).
- Simulation with a seeded random generator checks your reasoning.

## Key terms

- **Sample space:** All possible outcomes.
- **Event:** A set of outcomes.
- **Conditional probability:** The probability of an event given that another has occurred.
- **Independent events:** Events where one doesn't affect the probability of the other.
- **Joint probability:** The probability that two events both occur.
