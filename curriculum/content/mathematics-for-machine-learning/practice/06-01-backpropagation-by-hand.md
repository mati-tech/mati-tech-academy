---
title: Backpropagate through a two-layer network
kind: homework
submit: text
points: 20
minutes: 150
---

## Task

Build a network with **two inputs**, **two hidden units** (sigmoid) and **one output** with a sigmoid, trained with binary cross-entropy:

```text
z = W1 · x + b1      (W1 is 2×2, b1 has 2 entries)
h = σ(z)
o = w2 · h + b2      (w2 has 2 entries)
p = σ(o)
L = −[y·ln p + (1 − y)·ln(1 − p)]
```

1. Draw the computational graph.
2. Derive the gradients by hand. Show that dL/do = p − y.
3. Implement the forward and backward passes in NumPy for one example, and check every gradient numerically.
4. Train the network on the XOR problem (inputs (0,0), (0,1), (1,0), (1,1); labels 0, 1, 1, 0) with gradient descent over all four examples. Report the loss every 500 steps and the final predictions. (Use a random initialisation with a fixed seed; if it gets stuck, try another seed or learning rate and say so.)
5. Explain in a paragraph why a model without a hidden layer (logistic regression) cannot solve XOR.

## What to hand in

Your graph, derivations, code with the gradient check, training output and explanation.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct graph and hand-derived gradients, including dL/do = p − y | 6 |
| Forward/backward code that passes the numerical check | 6 |
| Network trained on XOR with correct final predictions | 5 |
| Correct explanation of why a linear model can't solve XOR | 3 |
