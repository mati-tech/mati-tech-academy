---
title: Gradient descent
module: 2
position: 3
minutes: 35
objectives:
  - Implement gradient descent for a linear model from scratch
  - Explain the effect of the learning rate
  - Recognise convergence, divergence and slow progress
  - Know the limits of gradient descent (local minima, scaling)
skills: [calculus-for-ml, optimisation-for-ml]
sources:
  - title: "Goodfellow, Bengio and Courville: Deep Learning, 4.3 Gradient-based optimization"
    url: https://www.deeplearningbook.org/contents/numerical.html
  - title: "Google Machine Learning Crash Course: Gradient descent"
    url: https://developers.google.com/machine-learning/crash-course/linear-regression/gradient-descent
---

## Why this matters

Gradient descent is the engine of modern machine learning: linear and logistic regression, neural networks and large language models are all trained with variants of it. You now have every piece: a loss, its gradient, and the idea of stepping downhill. In this lesson you'll write the whole algorithm in a few lines.

## The algorithm

Start with some parameters, then repeat:

1. Compute the gradient of the loss at the current parameters.
2. Take a step **against** it: **parameters ← parameters − η · gradient**.

η (eta) is the **learning rate**: the step size. Stop after a fixed number of steps, or when the loss stops improving.

## Fitting a line

```python
import numpy as np

x = np.array([1.0, 2.0, 3.0, 4.0])
y = np.array([3.1, 4.9, 7.2, 8.8])

def loss(w, b):
    return np.mean((w * x + b - y) ** 2)

def gradient(w, b):
    e = w * x + b - y
    return np.mean(2 * e * x), np.mean(2 * e)

w, b = 0.0, 0.0
lr = 0.05
for step in range(1, 1001):
    dw, db = gradient(w, b)
    w -= lr * dw
    b -= lr * db
    if step in (1, 10, 100, 1000):
        print(f"step {step:4d}: w = {w:.3f}, b = {b:.3f}, loss = {loss(w, b):.4f}")

w_best, b_best = np.polyfit(x, y, 1)      # exact least-squares answer for comparison
print(f"exact:      w = {w_best:.3f}, b = {b_best:.3f}")
```

Output:

```text
step    1: w = 1.743, b = 0.600, loss = 1.1587
step   10: w = 2.069, b = 0.772, loss = 0.0443
step  100: w = 1.973, b = 1.053, loss = 0.0221
step 1000: w = 1.940, b = 1.150, loss = 0.0205
exact:      w = 1.940, b = 1.150
```

The loss falls quickly at first, then more slowly as the slope flattens near the minimum. After 1,000 steps, gradient descent agrees with the exact solution.

## The learning rate

Run the same descent for 50 steps with different learning rates:

```python
import numpy as np

x = np.array([1.0, 2.0, 3.0, 4.0])
y = np.array([3.1, 4.9, 7.2, 8.8])

def run(lr, steps=50):
    w = b = 0.0
    for _ in range(steps):
        e = w * x + b - y
        w -= lr * np.mean(2 * e * x)
        b -= lr * np.mean(2 * e)
    return np.mean((w * x + b - y) ** 2)

for lr in [0.001, 0.01, 0.05, 0.1, 0.2]:
    print(f"lr = {lr}: loss after 50 steps = {run(lr):.4g}")
```

Output:

```text
lr = 0.001: loss after 50 steps = 7.601
lr = 0.01: loss after 50 steps = 0.04439
lr = 0.05: loss after 50 steps = 0.02763
lr = 0.1: loss after 50 steps = 0.02204
lr = 0.2: loss after 50 steps = 3.413e+38
```

- **Too small** (0.001): safe but very slow.
- **Good** (0.01 to 0.1): fast progress.
- **Too large** (0.2): each step overshoots the minimum by more than the last, and the loss **explodes** (divergence).

Picture a ball in a valley: small steps roll slowly down; huge steps jump across the valley, each time landing higher on the other side.

In practice: try values spaced by factors of about 3 or 10 (0.001, 0.003, 0.01, ...), plot the loss over steps, and pick the largest rate that decreases the loss smoothly. Many optimisers also reduce the rate during training (learning-rate schedules, lesson 6.2).

## Limits of gradient descent

- **Local minima and saddle points:** for non-convex losses (neural networks), descent can stop in a point that's not the best overall. In practice, for large networks, this matters less than you'd expect, but it's why initialisation and randomness matter.
- **Feature scaling:** if one feature ranges in thousands and another in fractions, the loss surface is a long, narrow valley and descent zig-zags slowly. **Standardising features** (mean 0, standard deviation 1) helps a lot.
- **Cost per step:** using all the data for every step is expensive; **stochastic** and **mini-batch** gradient descent (lesson 6.2) use small samples instead.

The loss of linear regression is **convex** (bowl-shaped), so it has a single minimum and gradient descent with a suitable learning rate finds it.

## Common mistakes

- **Adding the gradient** instead of subtracting it.
- **Updating w before computing the gradient for b**, so b uses the new w. Compute all gradients first, then update.
- **A learning rate that diverges** (`nan` or `inf` losses): reduce it.
- **Unscaled features** making training extremely slow.

## Try it

1. Change the code to stop when the loss improves by less than 1e-10 between steps, and print how many steps that took with lr = 0.05.
2. Multiply `x` by 100 (so values are 100–400) and run with lr = 0.05. What happens, and why? What learning rate works now?

Possible answers: 1. With the test "previous loss − new loss < 1e-10", it stops after 534 steps. 2. The loss explodes to `inf`/`nan`: larger x values make the gradient for w much larger, so the same learning rate overshoots. A much smaller rate (around 1e-5 or below) is needed, and then b learns very slowly, which shows why feature scaling matters.

## Summary

- Gradient descent repeats: parameters ← parameters − η · gradient.
- The learning rate controls step size: too small is slow, too large diverges.
- Convex losses have one minimum; neural network losses don't, but descent works well in practice.
- Scale features, compute all gradients before updating, and watch the loss curve.

## Key terms

- **Gradient descent:** Iteratively moving parameters against the gradient to reduce the loss.
- **Learning rate (η):** The step size in gradient descent.
- **Convergence / divergence:** The loss settling at a minimum / growing without bound.
- **Convex function:** A bowl-shaped function with a single minimum.
- **Feature scaling:** Transforming features to similar ranges.
