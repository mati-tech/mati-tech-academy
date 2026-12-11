---
title: Optimisation in practice
module: 6
position: 2
minutes: 30
objectives:
  - Explain stochastic and mini-batch gradient descent
  - Implement momentum and Adam
  - Use learning-rate schedules and read training curves
  - Recognise common optimisation problems
skills: [optimisation-for-ml]
sources:
  - title: "Kingma and Ba (2014): Adam: A Method for Stochastic Optimization"
    url: https://arxiv.org/abs/1412.6980
  - title: "PyTorch documentation: torch.optim"
    url: https://pytorch.org/docs/stable/optim.html
  - title: "Goodfellow, Bengio and Courville: Deep Learning, Chapter 8 (Optimization)"
    url: https://www.deeplearningbook.org/contents/optimization.html
---

## Why this matters

Plain gradient descent works for small problems, but real training uses millions of examples and difficult loss surfaces. Three ideas make it practical: computing gradients on **mini-batches**, adding **momentum**, and **adapting** the step size per parameter (Adam). They're the default choices in every deep learning framework, so it pays to know what they do.

## Stochastic and mini-batch gradient descent

Computing the gradient on the full dataset for every step is expensive. Instead:

- **Stochastic gradient descent (SGD):** use one random example per step.
- **Mini-batch gradient descent:** use a small random batch (often 32 to 512 examples) per step. This is what "SGD" usually means in practice.

The mini-batch gradient is a noisy estimate of the full gradient (lesson 4.2: an average over a sample). The noise is fine, even helpful for escaping poor regions, and each step is far cheaper. One pass over all training data is an **epoch**.

## Momentum

On a long, narrow valley, plain gradient descent zig-zags across the valley and creeps along it. **Momentum** keeps a running average of past gradients, a "velocity", so consistent directions build up speed and oscillations cancel:

v ← β·v + g,  θ ← θ − η·v (β is typically 0.9)

## Adam

**Adam** keeps running averages of both the gradient (m) and the squared gradient (s), and divides by √s, so each parameter gets its own effective step size:

m ← β₁m + (1 − β₁)g,  s ← β₂s + (1 − β₂)g²,
correct the start-up bias: m̂ = m/(1 − β₁ᵗ), ŝ = s/(1 − β₂ᵗ),
θ ← θ − η · m̂ / (√ŝ + ε)

Defaults: β₁ = 0.9, β₂ = 0.999, ε = 1e-8, and often η = 0.001.

## Comparing them

A stretched bowl, f(x, y) = x² + 100y², starting at (−4, 1), with 100 steps each:

```python
import numpy as np

def grad(p):
    return np.array([2 * p[0], 200 * p[1]])

def f(p):
    return p[0] ** 2 + 100 * p[1] ** 2

def gd(lr=0.009, steps=100):
    p = np.array([-4.0, 1.0])
    for _ in range(steps):
        p = p - lr * grad(p)
    return p

def momentum(lr=0.005, beta=0.9, steps=100):
    p, v = np.array([-4.0, 1.0]), np.zeros(2)
    for _ in range(steps):
        v = beta * v + grad(p)
        p = p - lr * v
    return p

def adam(lr=0.1, b1=0.9, b2=0.999, eps=1e-8, steps=100):
    p, m, s = np.array([-4.0, 1.0]), np.zeros(2), np.zeros(2)
    for t in range(1, steps + 1):
        g = grad(p)
        m = b1 * m + (1 - b1) * g
        s = b2 * s + (1 - b2) * g ** 2
        m_hat, s_hat = m / (1 - b1 ** t), s / (1 - b2 ** t)
        p = p - lr * m_hat / (np.sqrt(s_hat) + eps)
    return p

for name, opt in [("gradient descent", gd), ("momentum", momentum), ("Adam", adam)]:
    p = opt()
    print(f"{name:16s} final point {p.round(4)}, f = {f(p):.6f}")
```

Output:

```text
gradient descent final point [-0.6504  0.    ], f = 0.423075
momentum         final point [0.0105 0.0014], f = 0.000293
Adam             final point [0.0214 0.0029], f = 0.001322
```

Plain gradient descent must use a small learning rate (the steep y-direction diverges at 0.01 or above), so it crawls along the shallow x-direction. Momentum and Adam reach the minimum at (0, 0) much faster. On real problems the ranking varies, which is why people try a few optimisers and learning rates.

## Learning-rate schedules

A rate that's good early can be too large later, when you need fine steps near the minimum. Common schedules:

- **Step decay:** divide the rate by 10 every few epochs.
- **Cosine decay:** smoothly lower the rate to near zero.
- **Warm-up:** start small and increase over the first steps (standard for large transformers), then decay.

## Reading training curves

Plot the training and validation loss per epoch:

| What you see | Likely cause | Try |
| --- | --- | --- |
| Loss jumps up, `nan` | Learning rate too high, exploding gradients | Lower the rate, clip gradients |
| Loss falls very slowly | Rate too low, poor scaling | Raise the rate, standardise features |
| Training loss falls, validation loss rises | Overfitting | Regularisation, more data, early stopping |
| Both stay high | Model too simple, or a bug | Bigger model, check data and gradients |

**Early stopping** keeps the parameters from the epoch with the lowest validation loss.

## Common mistakes

- **Not shuffling** data between epochs, so batches are biased.
- **Changing several things at once** (batch size, rate, optimiser) and not knowing what helped.
- **Judging by training loss only.**
- **Forgetting that batch size and learning rate interact:** bigger batches often allow larger rates.

## Try it

1. In the comparison, increase plain gradient descent's learning rate to 0.011. What happens, and why?
2. Why does Adam's update size stay roughly η per step for each parameter, regardless of the gradient's scale?

Possible answers: 1. It diverges: for the y-direction, each step multiplies y by (1 − 0.011·200) = −1.2, so |y| grows. 2. Because it divides the averaged gradient m̂ by √ŝ, the root of the averaged squared gradient: if all gradients for a parameter are similar, m̂/√ŝ is about ±1, so the step is about η.

## Summary

- Mini-batch SGD estimates gradients from small random batches; an epoch is one pass over the data.
- Momentum accumulates consistent directions; Adam adapts step sizes per parameter.
- Schedules lower (or warm up) the learning rate over time.
- Training curves diagnose rates that are too high or too low, overfitting and underfitting.

## Key terms

- **Mini-batch:** A small random subset of training examples used for one step.
- **Epoch:** One pass over the whole training set.
- **Momentum:** Using a running average of gradients to smooth and speed up descent.
- **Adam:** An optimiser with per-parameter adaptive step sizes.
- **Learning-rate schedule:** A rule for changing the learning rate during training.
- **Early stopping:** Stopping training when validation performance stops improving.
