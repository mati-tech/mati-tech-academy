---
title: Derivatives
module: 1
position: 3
minutes: 30
objectives:
  - Explain a derivative as a slope and a rate of change
  - Estimate a derivative numerically with a small step
  - Use the derivative to find where a function is smallest
  - Connect derivatives to improving a model
skills: [calculus-for-ml]
sources:
  - title: "OpenStax: Calculus Volume 1, Chapter 3 (Derivatives)"
    url: https://openstax.org/books/calculus-volume-1/pages/3-introduction
  - title: "3Blue1Brown: Essence of calculus"
    url: https://www.3blue1brown.com/topics/calculus
---

## Why this matters

In lesson 1.1 we tried values of w by hand to make the loss small. The **derivative** tells us, at the current w, whether increasing w makes the loss go up or down, and how fast. That single number is what lets models with millions of parameters improve automatically.

## The idea: slope

For a straight line, the slope is "rise over run": how much y changes when x increases by 1. For a curve, the slope changes from point to point. The **derivative** f′(x) is the slope of the curve **at** x: the slope of the line that just touches the curve there (the tangent).

We get it by taking two points very close together:

f′(x) ≈ (f(x + h) − f(x)) / h, for a very small h

and the exact derivative is the **limit** as h shrinks to 0.

## Estimating derivatives numerically

```python
def f(x):
    return x ** 2

def derivative(f, x, h=1e-6):
    return (f(x + h) - f(x - h)) / (2 * h)    # central difference: more accurate

for x in [-2, 0, 1, 3]:
    print(x, round(derivative(f, x), 4))
```

Output:

```text
-2 -4.0
0 0.0
1 2.0
3 6.0
```

For f(x) = x² the derivative is 2x: negative to the left of 0 (the curve goes down), 0 at the bottom, positive to the right. The **central difference** (using x + h and x − h) is more accurate than the one-sided version, and it's how programmers check hand-derived gradients ("gradient checking").

## What the sign and size mean

- f′(x) > 0: f increases if x increases.
- f′(x) < 0: f decreases if x increases.
- f′(x) = 0: a flat point: a minimum, a maximum or a plateau.
- A large |f′(x)| means f changes quickly there.

To make f smaller, **move x in the direction opposite to the sign of the derivative**. That's the core of gradient descent (lesson 2.3).

## The loss from lesson 1.1

Recall loss(w) = mean((w × size − price)²). Let's compute its derivative at a few values of w:

```python
import numpy as np

size = np.array([1.0, 2.0, 3.0, 4.0])
price = np.array([2.1, 3.9, 6.2, 7.8])

def loss(w):
    return np.mean((w * size - price) ** 2)

def derivative(f, x, h=1e-6):
    return (f(x + h) - f(x - h)) / (2 * h)

for w in [1.0, 1.99, 3.0]:
    print(f"w = {w}: loss = {loss(w):.4f}, slope = {derivative(loss, w):.3f}")
```

Output:

```text
w = 1.0: loss = 7.3750, slope = -14.850
w = 1.99: loss = 0.0243, slope = -0.000
w = 3.0: loss = 7.6750, slope = 15.150
```

At w = 1 the slope is negative, so increasing w lowers the loss; at w = 3 it's positive, so decreasing w helps. At w = 1.99 the slope is (almost) 0: we're at the minimum.

## Common derivatives

You'll derive more in lesson 2.1, but these come up constantly:

| f(x) | f′(x) |
| --- | --- |
| c (constant) | 0 |
| x | 1 |
| xⁿ | n·xⁿ⁻¹ |
| eˣ | eˣ |
| ln(x) | 1/x |
| σ(x) (sigmoid) | σ(x)·(1 − σ(x)) |

## Common mistakes

- **Choosing h too small** in numerical derivatives: around 1e-12, rounding errors take over. Values like 1e-5 to 1e-7 work well for ordinary functions.
- **Reading f′(x) = 0 as "minimum"** without checking: it could be a maximum or a flat region.
- **Forgetting the derivative is local:** it describes the slope at one point only.

## Try it

1. Estimate the derivative of f(x) = x³ at x = 2 numerically, and compare with the rule n·xⁿ⁻¹.
2. Check numerically that the derivative of the sigmoid at 0 equals σ(0)(1 − σ(0)).

Possible answers: 1. About 12.0; the rule gives 3 × 2² = 12. 2. Both are 0.25 (σ(0) = 0.5, and 0.5 × 0.5 = 0.25).

## Summary

- The derivative is the slope of a function at a point: the rate of change.
- Estimate it with (f(x + h) − f(x − h)) / 2h; use this to check hand-derived formulas.
- Its sign tells you which way to move to decrease a function; zero marks flat points.
- For the loss of a model, the derivative tells you how to change each parameter.

## Key terms

- **Derivative:** The instantaneous rate of change of a function; the slope of its tangent.
- **Tangent line:** The line that touches a curve at one point with the same slope.
- **Limit:** The value an expression approaches as a quantity (here h) approaches a value.
- **Central difference:** A numerical derivative using points on both sides of x.
- **Gradient checking:** Comparing analytic derivatives with numerical ones to find bugs.
