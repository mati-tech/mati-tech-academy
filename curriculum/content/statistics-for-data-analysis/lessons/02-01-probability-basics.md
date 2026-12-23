---
title: Probability basics
module: 2
position: 1
minutes: 30
objectives:
  - Apply rules of probability
  - Use conditional probability and independence
  - "Apply Bayes' theorem"
skills: [descriptive-statistics-probability]
sources:
  - title: "Seeing Theory: basic probability and compound probability"
    url: https://seeing-theory.brown.edu/basic-probability/index.html
  - title: "OpenIntro Statistics, chapter 3"
    url: https://www.openintro.org/book/os/
---

## Why this matters

Probability is the language of uncertainty underneath all of statistics: p-values, confidence intervals and machine learning all rest on it. It also prevents everyday errors, such as believing a 99%-accurate fraud alert means a 99% chance of fraud.

## Basic rules

For events A and B, with probabilities between 0 and 1:

- **Complement**: P(not A) = 1 − P(A).
- **Addition**: P(A or B) = P(A) + P(B) − P(A and B). If A and B can't both happen (mutually exclusive), P(A or B) = P(A) + P(B).
- **Multiplication**: P(A and B) = P(A) × P(B | A). If A and B are **independent**, P(A and B) = P(A) × P(B).
- **Conditional probability**: P(A | B) = P(A and B) ÷ P(B), the probability of A **given** that B happened.

Example: 30% of customers use the app, and 40% of app users order weekly. P(app and weekly) = 0.3 × 0.4 = 0.12.

"At least one" problems use the complement: if each of 5 independent servers is down with probability 0.02, P(at least one down) = 1 − 0.98⁵ ≈ 0.096.

## Simulation checks intuition

```python
import random

random.seed(10)
N = 100_000
at_least_one = sum(any(random.random() < 0.02 for _ in range(5)) for _ in range(N)) / N
print(f"P(at least one of 5 servers down): simulated {at_least_one:.3f}, exact {1 - 0.98**5:.3f}")

same_birthday = 0
for _ in range(20_000):
    days = [random.randrange(365) for _ in range(23)]
    same_birthday += len(set(days)) < 23
print(f"P(two of 23 people share a birthday): {same_birthday / 20_000:.2f}")
```

```text
P(at least one of 5 servers down): simulated 0.096, exact 0.096
P(two of 23 people share a birthday): 0.51
```

The birthday result (about 0.5 with only 23 people) surprises most people, which is why checking with a simulation is a useful habit.

## Bayes' theorem and the base-rate trap

Bayes' theorem reverses a conditional probability:

P(A | B) = P(B | A) × P(A) ÷ P(B)

A fraud model flags 99% of fraudulent transactions (sensitivity) and wrongly flags 2% of legitimate ones. Fraud is rare: 0.1% of transactions. If a transaction is flagged, what's the chance it's fraud?

```python
p_fraud = 0.001
p_flag_given_fraud = 0.99
p_flag_given_ok = 0.02
p_flag = p_flag_given_fraud * p_fraud + p_flag_given_ok * (1 - p_fraud)        # total probability
p_fraud_given_flag = p_flag_given_fraud * p_fraud / p_flag
print(f"P(flagged) = {p_flag:.4f}; P(fraud | flagged) = {p_fraud_given_flag:.1%}")

per_million = 1_000_000
frauds, oks = per_million * p_fraud, per_million * (1 - p_fraud)
print(f"in {per_million:,} transactions: {frauds * p_flag_given_fraud:,.0f} true alerts vs {oks * p_flag_given_ok:,.0f} false alerts")
```

```text
P(flagged) = 0.0210; P(fraud | flagged) = 4.7%
in 1,000,000 transactions: 990 true alerts vs 19,980 false alerts
```

Despite "99% accuracy", fewer than 5% of flagged transactions are fraud, because legitimate transactions are so much more common. Thinking in **counts** (natural frequencies) makes this obvious. The same logic applies to medical tests, spam filters and security alerts.

## Independence in practice

Many calculations assume independence, but real events are often linked: servers in the same data centre fail together; a customer's orders are correlated. Assuming independence when it doesn't hold can make rare disasters look impossibly unlikely.

## Common mistakes

- **Confusing P(A | B) with P(B | A)** ("most fraud is flagged" is not "most flags are fraud").
- **Ignoring base rates.**
- **Adding probabilities of events that can happen together.**
- **Assuming independence** without reason.
- **The gambler's fallacy**: after five heads, tails isn't "due".

## Try it

1% of users are bots. A bot detector catches 95% of bots and wrongly flags 3% of humans. What share of flagged users are bots?

Possible answer: P(flag) = 0.95 × 0.01 + 0.03 × 0.99 = 0.0392; P(bot | flag) = 0.0095 ÷ 0.0392 ≈ 24%. Per 10 000 users: 95 bots flagged versus 297 humans flagged.

## Summary

- Use the complement, addition and multiplication rules; conditional probability is P(A and B) ÷ P(B).
- Bayes' theorem reverses conditionals; with rare events, base rates dominate, so many alerts are false.
- Check intuition with simulation and natural frequencies, and don't assume independence lightly.

## Key terms

- **Probability:** A number from 0 to 1 describing how likely an event is.
- **Conditional probability:** The probability of A given B.
- **Independence:** One event doesn't change the probability of another.
- **Bayes' theorem:** A rule for reversing conditional probabilities.
- **Base rate:** How common something is before any evidence.
