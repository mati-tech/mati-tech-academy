---
title: Differentiation rules and the chain rule
module: 2
position: 1
minutes: 30
objectives:
  - Apply the sum, constant, product and quotient rules
  - Apply the chain rule to functions inside functions
  - Differentiate a squared-error loss and the sigmoid
  - Check derivatives numerically
skills: [calculus-for-ml]
sources:
  - title: "OpenStax: Calculus Volume 1, 3.3 Differentiation rules"
    url: https://openstax.org/books/calculus-volume-1/pages/3-3-differentiation-rules
  - title: "OpenStax: Calculus Volume 1, 3.6 The chain rule"
    url: https://openstax.org/books/calculus-volume-1/pages/3-6-the-chain-rule
---

## Why this matters

Numerical derivatives are great for checking, but too slow for training: a model with a million parameters would need a million extra loss evaluations per step. Instead, we derive exact formulas with a few rules. The most important is the **chain rule**, because models are functions inside functions inside functions, and backpropagation (lesson 6.1) is the chain rule applied systematically.

## The basic rules

For functions f and g and a constant c:

| Rule | Formula | Example |
| --- | --- | --- |
| Constant multiple | (c·f)′ = c·f′ | (5x²)′ = 10x |
| Sum | (f + g)′ = f′ + g′ | (x² + 3x)′ = 2x + 3 |
| Product | (f·g)′ = f′·g + f·g′ | (x·eˣ)′ = eˣ + x·eˣ |
| Quotient | (f/g)′ = (f′·g − f·g′) / g² | (1/x)′ = −1/x² |

## The chain rule

If y = f(g(x)), an outer function applied to an inner one:

**dy/dx = f′(g(x)) · g′(x)**

"Derivative of the outside (keeping the inside as it is), times derivative of the inside."

Example: y = (3x + 1)². Outside: u², derivative 2u. Inside: u = 3x + 1, derivative 3. So y′ = 2(3x + 1) · 3 = 6(3x + 1).

Example: y = e^(−2x). Outside eᵘ, inside u = −2x. So y′ = e^(−2x) · (−2).

Think of it as rates multiplying: if u changes 3 times as fast as x, and y changes 2u times as fast as u, then y changes 2u · 3 times as fast as x.

## The squared error of one example

For a model prediction ŷ = w·x and the loss L = (w·x − y)²:

- Outside: u², derivative 2u. Inside: u = w·x − y, derivative with respect to w is x.
- So **dL/dw = 2(w·x − y)·x**.

For the mean over n examples, the derivative is the mean of these: dL/dw = (2/n) Σ (w·xᵢ − yᵢ)·xᵢ. Let's check it against the numerical derivative from lesson 1.3:

```python
import numpy as np

size = np.array([1.0, 2.0, 3.0, 4.0])
price = np.array([2.1, 3.9, 6.2, 7.8])

def loss(w):
    return np.mean((w * size - price) ** 2)

def grad(w):                                   # our formula
    return np.mean(2 * (w * size - price) * size)

def numeric(f, x, h=1e-6):
    return (f(x + h) - f(x - h)) / (2 * h)

for w in [1.0, 3.0]:
    print(w, round(grad(w), 6), round(numeric(loss, w), 6))
```

Output:

```text
1.0 -14.85 -14.85
3.0 15.15 15.15
```

They match, so the formula is right. Setting the derivative to 0 also gives the best w exactly: Σ(w·xᵢ − yᵢ)xᵢ = 0, so w = Σxᵢyᵢ / Σxᵢ² = 59.7 / 30 = 1.99.

## The sigmoid's derivative

σ(z) = (1 + e^(−z))^(−1). Chain rule: outside u^(−1) with derivative −u^(−2); inside u = 1 + e^(−z) with derivative −e^(−z). Multiply:

σ′(z) = e^(−z) / (1 + e^(−z))² = σ(z)·(1 − σ(z))

The last step is algebra (try it). This neat form is why the sigmoid was popular: its derivative reuses the value already computed. It also shows a weakness: for large |z|, σ(z) is close to 0 or 1, so σ′(z) is tiny, and learning slows down ("vanishing gradients").

## Common mistakes

- **Forgetting the inner derivative** in the chain rule: (3x + 1)² ≠ 2(3x + 1).
- **Treating (f·g)′ as f′·g′**: that's not the product rule.
- **Sign errors** with e^(−x).
- **Not checking**: a quick numerical check catches most mistakes.

## Try it

1. Differentiate y = ln(1 + x²).
2. For L = (w·x + b − y)², find dL/db.
3. Check your answer to 1 numerically at x = 2.

Possible answers: 1. Outside ln(u) → 1/u; inside 1 + x² → 2x; so y′ = 2x / (1 + x²). 2. The inside's derivative with respect to b is 1, so dL/db = 2(w·x + b − y). 3. At x = 2: 4/5 = 0.8; the numerical derivative also gives 0.8.

## Summary

- Sum, constant, product and quotient rules handle combinations of functions.
- Chain rule: derivative of the outside (at the inside) times derivative of the inside.
- The squared error w.r.t. w gives 2(w·x − y)·x; averaged for a dataset.
- σ′(z) = σ(z)(1 − σ(z)), which becomes tiny for large |z|.
- Always check derivations numerically.

## Key terms

- **Chain rule:** The rule for differentiating a composition of functions.
- **Composition:** Applying one function to the result of another, f(g(x)).
- **Analytic derivative:** An exact formula for the derivative.
- **Vanishing gradient:** Gradients becoming so small that learning nearly stops.
