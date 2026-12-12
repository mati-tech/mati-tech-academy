---
title: A neural network in NumPy
kind: homework
submit: [link, text]
points: 20
minutes: 120
---

## Task

Build and train a two-layer network using only NumPy (no PyTorch or scikit-learn models), starting from the lesson code if you like.

1. Generate a dataset with `sklearn.datasets.make_circles(n_samples=600, noise=0.1, factor=0.5, random_state=0)` and split it 75/25 into training and test sets.
2. Implement the forward pass, binary cross-entropy loss, backpropagation and gradient descent for a network with one hidden ReLU layer.
3. Train with 16 hidden units and record the training loss every 100 steps.
4. Compare test accuracy for hidden sizes 2, 8 and 32, and for a version without ReLU (linear hidden layer).
5. Check your gradients: for two weights, compare your backprop gradient with a numerical estimate (f(w + ε) − f(w − ε)) / 2ε with ε = 1e-5.

## What to hand in

A link to your notebook or script, and a text answer with: the loss values from step 3, a table of results for step 4 with a two-sentence explanation, and the two gradient comparisons from step 5.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct forward pass and loss | 4 |
| Correct backpropagation and update | 6 |
| Hidden-size and no-ReLU comparison with a sound explanation | 5 |
| Gradient check close to backprop values | 3 |
| Clear, runnable code | 2 |
