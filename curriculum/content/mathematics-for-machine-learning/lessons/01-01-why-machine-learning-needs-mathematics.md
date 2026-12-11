---
title: Why machine learning needs mathematics
module: 1
position: 1
minutes: 20
preview: true
objectives:
  - See where calculus, probability and optimisation appear in machine learning
  - Describe how a model "learns" by minimising a loss
  - Set up Python with NumPy for the course
  - Know how to study mathematics effectively
skills: [optimisation-for-ml]
sources:
  - title: "Deisenroth, Faisal and Ong: Mathematics for Machine Learning"
    url: https://mml-book.github.io/
  - title: "NumPy: the absolute basics for beginners"
    url: https://numpy.org/doc/stable/user/absolute_beginners.html
---

## Why this matters

You can train a model with three lines of scikit-learn. But when it doesn't learn, overfits, or gives confident nonsense, the explanation is mathematical: a learning rate that's too large, a loss that doesn't match the problem, probabilities that ignore a base rate. This course gives you the mathematics to understand **why** models behave as they do, without turning into a pure maths degree. Every idea is checked in Python.

## Learning is minimising a loss

Almost every machine learning model follows the same recipe:

1. A **model** with adjustable numbers called **parameters**. For a straight line, prediction = w × x + b, with parameters w and b.
2. A **loss function** that measures how wrong the predictions are on the training data, for example the average squared error.
3. An **optimiser** that changes the parameters step by step to make the loss smaller.

A tiny example: predict a price from a size, with one parameter w (prediction = w × size).

```python
import numpy as np

size = np.array([1.0, 2.0, 3.0, 4.0])
price = np.array([2.1, 3.9, 6.2, 7.8])

for w in [1.0, 1.5, 2.0, 2.5]:
    loss = np.mean((w * size - price) ** 2)
    print(f"w = {w}: loss = {loss:.3f}")
```

Output:

```text
w = 1.0: loss = 7.375
w = 1.5: loss = 1.825
w = 2.0: loss = 0.025
w = 2.5: loss = 1.975
```

The loss is smallest near w = 2. Trying values by hand doesn't scale to models with millions of parameters. **Calculus** tells us which direction to move each parameter (module 2), and **gradient descent** moves them automatically.

## Where each topic appears

| Topic | Where you'll meet it in ML |
| --- | --- |
| Functions, exp and log | Sigmoid and softmax outputs, log-probabilities, log scales |
| Derivatives and gradients | How every neural network and many other models are trained |
| Probability and Bayes | Classifiers that output probabilities, spam filters, medical tests, uncertainty |
| Distributions and sampling | Modelling data and noise, train/test splits, confidence in results |
| Likelihood and entropy | Where loss functions such as cross-entropy come from |
| Backpropagation | How deep learning frameworks compute gradients |

Linear algebra (vectors and matrices) is the other pillar; it has its own course. Here we use only simple NumPy arrays.

## Setting up

You need Python 3 with NumPy (and Matplotlib for optional plots):

```bash
pip install numpy matplotlib
```

Run examples in Jupyter or any editor. Change the numbers and re-run: that's the fastest way to build intuition.

## How to study maths

- **Work with pen and paper** for the short derivations, then **check in Python**.
- **Use small numbers** first: if you can't do it with 3 data points, you won't understand it with 3 million.
- **Ask what each symbol means** in words. "The derivative is the slope" is more useful than memorising rules.
- **Don't skip the Try it sections.** Mathematics is learned by doing.

## Common mistakes

- **Trying to memorise formulas** without understanding what they measure.
- **Skipping maths entirely** and treating models as magic boxes.
- **Getting stuck on notation:** Σ (sum), Π (product) and subscripts are just compact ways of writing loops.

## Try it

1. Extend the example to try w from 1.5 to 2.5 in steps of 0.1 (`np.arange(1.5, 2.51, 0.1)`). Which w gives the smallest loss?
2. In your own words: what are the model, the parameters, the loss and the optimiser in the example?

Possible answers: 1. On a 0.1 grid, w = 2.0 (a finer search finds about 1.99, the exact best value). 2. The model is price = w × size; the parameter is w; the loss is the mean squared error; the "optimiser" is us trying values by hand.

## Summary

- ML models learn by adjusting parameters to minimise a loss.
- Calculus gives the direction to move; probability and statistics describe data and uncertainty; likelihood and entropy explain the losses.
- Learn actively: small examples, pen and paper, then Python.

## Key terms

- **Parameter:** A number in a model that is learned from data.
- **Loss function:** A measure of how wrong a model's predictions are.
- **Optimiser:** An algorithm that adjusts parameters to reduce the loss.
- **Mean squared error (MSE):** The average of the squared differences between predictions and true values.
