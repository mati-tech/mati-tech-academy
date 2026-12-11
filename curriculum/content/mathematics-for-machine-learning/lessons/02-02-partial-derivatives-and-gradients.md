---
title: Partial derivatives and gradients
module: 2
position: 2
minutes: 30
objectives:
  - Compute partial derivatives of functions of several variables
  - Collect them into a gradient vector
  - Explain why the gradient points in the direction of steepest increase
  - Compute the gradient of a linear model's loss with NumPy
skills: [calculus-for-ml]
sources:
  - title: "OpenStax: Calculus Volume 3, 4.3 Partial derivatives"
    url: https://openstax.org/books/calculus-volume-3/pages/4-3-partial-derivatives
  - title: "OpenStax: Calculus Volume 3, 4.6 Directional derivatives and the gradient"
    url: https://openstax.org/books/calculus-volume-3/pages/4-6-directional-derivatives-and-the-gradient
---

## Why this matters

Real models have many parameters: a line has two (w and b), a neural network millions. We need to know how the loss changes with **each** parameter. Partial derivatives answer that for one parameter at a time, and the **gradient** collects them all into one vector, the direction that training follows (backwards).

## Partial derivatives

For a function of several variables, the **partial derivative** with respect to one variable treats all the others as constants. For f(x, y) = x²y + 3y:

- ∂f/∂x = 2xy (y is a constant, so x²y differentiates like 2x times a constant; 3y disappears)
- ∂f/∂y = x² + 3

At (x, y) = (1, 2): ∂f/∂x = 4 and ∂f/∂y = 4.

## The gradient

The **gradient** ∇f is the vector of all partial derivatives:

∇f(x, y) = (∂f/∂x, ∂f/∂y)

Two key facts:

1. ∇f points in the direction in which f **increases fastest**.
2. Its length says how steep that increase is. At a minimum (or any flat point), ∇f = 0.

So to **decrease** f fastest, move in the direction **−∇f**. Imagine standing on a hillside in fog: the gradient tells you which way is steepest uphill; you step the opposite way to go down.

## The gradient of a linear model's loss

Model: ŷ = w·x + b. Loss: L(w, b) = (1/n) Σ (w·xᵢ + b − yᵢ)². With the chain rule (lesson 2.1), writing eᵢ = w·xᵢ + b − yᵢ for the errors:

- ∂L/∂w = (2/n) Σ eᵢ·xᵢ
- ∂L/∂b = (2/n) Σ eᵢ

In NumPy, sums over examples become vectorised operations:

```python
import numpy as np

x = np.array([1.0, 2.0, 3.0, 4.0])
y = np.array([3.1, 4.9, 7.2, 8.8])

def loss(w, b):
    return np.mean((w * x + b - y) ** 2)

def gradient(w, b):
    e = w * x + b - y
    return np.array([np.mean(2 * e * x), np.mean(2 * e)])

w, b = 1.0, 0.0
g = gradient(w, b)
h = 1e-6
numeric = np.array([(loss(w + h, b) - loss(w - h, b)) / (2 * h),
                    (loss(w, b + h) - loss(w, b - h)) / (2 * h)])
print("analytic:", g.round(4))
print("numeric: ", numeric.round(4))
```

Output:

```text
analytic: [-19.85  -7.  ]
numeric:  [-19.85  -7.  ]
```

Both partial derivatives are negative: increasing w or b lowers the loss. The numerical check agrees.

## Many parameters at once

With d features, the model is ŷ = X·w + b, where X is an n × d matrix of examples and w a vector of d weights. The gradient for w becomes (2/n)·Xᵀ·e, a vector with one partial derivative per weight. You don't need matrix calculus to use this: it's the same formula as above, computed for every feature at once.

## Common mistakes

- **Forgetting to hold other variables constant** in partial derivatives.
- **Moving along +∇L** when you want to decrease the loss.
- **Python loops over examples** instead of vectorised NumPy: correct but very slow on big data.
- **Mixing up shapes** in the matrix version; print `.shape` often.

## Try it

1. For f(x, y) = 3x² + 2xy + y², find ∇f at (1, −1).
2. In the code above, which parameter's partial derivative is larger in size at (w, b) = (1, 0)? What does that mean?

Possible answers: 1. ∂f/∂x = 6x + 2y = 4; ∂f/∂y = 2x + 2y = 0; ∇f = (4, 0). 2. ∂L/∂w (−19.85) is larger in size than ∂L/∂b (−7): the loss is more sensitive to w here, because w is multiplied by x values up to 4.

## Summary

- A partial derivative changes one variable and holds the others constant.
- The gradient collects all partial derivatives; it points towards the steepest increase, and −∇ towards the steepest decrease.
- For a linear model with MSE: ∂L/∂w = (2/n)Σeᵢxᵢ and ∂L/∂b = (2/n)Σeᵢ.
- Vectorise with NumPy and check numerically.

## Key terms

- **Partial derivative:** The derivative with respect to one variable, holding the others fixed (symbol ∂).
- **Gradient (∇):** The vector of all partial derivatives.
- **Steepest ascent/descent:** The direction of fastest increase (+∇) or decrease (−∇).
- **Vectorisation:** Computing over whole arrays at once instead of loops.
