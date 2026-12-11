---
title: Backpropagation by hand
module: 6
position: 1
minutes: 35
objectives:
  - Draw a computational graph for a small network
  - Run the forward pass and store intermediate values
  - Apply the chain rule backwards to get every gradient
  - Check the gradients numerically and train the network
skills: [calculus-for-ml, optimisation-for-ml]
sources:
  - title: "Goodfellow, Bengio and Courville: Deep Learning, 6.5 Back-propagation"
    url: https://www.deeplearningbook.org/contents/mlp.html
  - title: "3Blue1Brown: Backpropagation calculus"
    url: https://www.3blue1brown.com/lessons/backpropagation-calculus
---

## Why this matters

Deep learning frameworks such as PyTorch compute gradients for millions of parameters automatically. They do it with **backpropagation**: the chain rule (lesson 2.1), applied backwards through the network, reusing values from the forward pass. Doing it once by hand for a tiny network removes the mystery, and helps you understand problems like vanishing gradients.

## A tiny network

One input x, one hidden unit with a sigmoid, one output:

```text
z1 = w1·x + b1        (hidden pre-activation)
h  = σ(z1)            (hidden activation)
ŷ  = w2·h + b2        (output)
L  = (ŷ − y)²         (loss)
```

Four parameters: w1, b1, w2, b2. As a **computational graph**, each line is a node that takes earlier values and produces a new one.

## Forward pass

Take x = 2, y = 1, and w1 = 0.5, b1 = 0, w2 = −1, b2 = 0.5:

- z1 = 0.5·2 + 0 = 1
- h = σ(1) ≈ 0.7311
- ŷ = −1·0.7311 + 0.5 ≈ −0.2311
- L = (−0.2311 − 1)² ≈ 1.5155

Keep every intermediate value: the backward pass needs them.

## Backward pass

Go from the loss back to each parameter, multiplying local derivatives (the chain rule):

1. dL/dŷ = 2(ŷ − y) = 2(−1.2311) ≈ −2.4621
2. Output layer: ŷ = w2·h + b2, so
   - dL/dw2 = dL/dŷ · h ≈ −2.4621 · 0.7311 ≈ −1.8001
   - dL/db2 = dL/dŷ · 1 ≈ −2.4621
   - dL/dh = dL/dŷ · w2 ≈ 2.4621 (passed further back)
3. Sigmoid: dh/dz1 = h(1 − h) ≈ 0.1966, so dL/dz1 = dL/dh · 0.1966 ≈ 0.4841
4. Hidden layer: z1 = w1·x + b1, so
   - dL/dw1 = dL/dz1 · x ≈ 0.9682
   - dL/db1 = dL/dz1 ≈ 0.4841

Each step uses only a **local** derivative and the gradient arriving from above. That's why backpropagation is efficient: one backward pass gives all gradients for about the cost of one forward pass.

## In code, with a numerical check

```python
import numpy as np

def sigmoid(z):
    return 1 / (1 + np.exp(-z))

def forward(params, x, y):
    w1, b1, w2, b2 = params
    z1 = w1 * x + b1
    h = sigmoid(z1)
    y_hat = w2 * h + b2
    return (y_hat - y) ** 2, (z1, h, y_hat)

def backward(params, x, y):
    w1, b1, w2, b2 = params
    _, (z1, h, y_hat) = forward(params, x, y)
    d_yhat = 2 * (y_hat - y)
    d_w2, d_b2 = d_yhat * h, d_yhat
    d_h = d_yhat * w2
    d_z1 = d_h * h * (1 - h)
    d_w1, d_b1 = d_z1 * x, d_z1
    return np.array([d_w1, d_b1, d_w2, d_b2])

params = np.array([0.5, 0.0, -1.0, 0.5])
x, y = 2.0, 1.0
print("loss:", round(forward(params, x, y)[0], 4))
print("backprop:", backward(params, x, y).round(4))

numeric = []
for i in range(4):
    step = np.zeros(4); step[i] = 1e-6
    numeric.append((forward(params + step, x, y)[0] - forward(params - step, x, y)[0]) / 2e-6)
print("numeric: ", np.array(numeric).round(4))
```

Output:

```text
loss: 1.5155
backprop: [ 0.9682  0.4841 -1.8    -2.4621]
numeric:  [ 0.9682  0.4841 -1.8    -2.4621]
```

The hand-derived gradients match the numerical ones.

## Training it

With gradients, training is gradient descent (lesson 2.3):

```python
import numpy as np

def sigmoid(z):
    return 1 / (1 + np.exp(-z))

params = np.array([0.5, 0.0, -1.0, 0.5])
x, y, lr = 2.0, 1.0, 0.1
for step in range(51):
    w1, b1, w2, b2 = params
    h = sigmoid(w1 * x + b1)
    y_hat = w2 * h + b2
    d_yhat = 2 * (y_hat - y)
    d_z1 = d_yhat * w2 * h * (1 - h)
    grads = np.array([d_z1 * x, d_z1, d_yhat * h, d_yhat])
    params -= lr * grads
    if step % 10 == 0:
        print(f"step {step:2d}: prediction = {y_hat:.4f}, loss = {(y_hat - y) ** 2:.6f}")
```

Output:

```text
step  0: prediction = -0.2311, loss = 1.515505
step 10: prediction = 0.9652, loss = 0.001213
step 20: prediction = 0.9987, loss = 0.000002
step 30: prediction = 1.0000, loss = 0.000000
step 40: prediction = 1.0000, loss = 0.000000
step 50: prediction = 1.0000, loss = 0.000000
```

Real networks do exactly this with vectors and matrices instead of single numbers, many examples per step, and many layers. Frameworks record the computational graph during the forward pass and run the backward pass for you (**automatic differentiation**): in PyTorch, `loss.backward()`.

## Vanishing and exploding gradients

In a deep network, the gradient reaching early layers is a **product** of many local derivatives. The sigmoid's derivative is at most 0.25, so after 10 sigmoid layers the gradient can shrink by a factor of 0.25¹⁰ ≈ 0.000001: early layers barely learn (**vanishing gradients**). Large weights can do the opposite (**exploding gradients**). Remedies include ReLU activations (derivative 1 for positive inputs), careful weight initialisation, normalisation layers, residual connections and gradient clipping.

## Common mistakes

- **Not storing forward values**, then recomputing them (slow) or using the wrong ones.
- **Forgetting a factor** in the chain, such as the input x in dL/dw1.
- **Updating weights in the middle of the backward pass**: compute all gradients first.
- **Skipping gradient checking** when writing backward code by hand.

## Try it

1. Change the loss to L = |ŷ − y| (MAE). What changes in the backward pass?
2. With the starting parameters, compute dL/dw1 if the hidden activation were ReLU (h = max(0, z1)) instead of the sigmoid.

Possible answers: 1. Only the first step: dL/dŷ = sign(ŷ − y) (here −1) instead of 2(ŷ − y); everything after it is the same chain. 2. z1 = 1 > 0, so h = 1 and dh/dz1 = 1. ŷ = −1·1 + 0.5 = −0.5; dL/dŷ = 2(−0.5 − 1) = −3; dL/dh = −3·(−1) = 3; dL/dz1 = 3; dL/dw1 = 3·2 = 6.

## Summary

- A network is a computational graph; the forward pass computes and stores values.
- Backpropagation applies the chain rule backwards, combining local derivatives with incoming gradients.
- One backward pass gives all gradients; check them numerically when writing them by hand.
- Products of many small derivatives cause vanishing gradients; ReLU, initialisation and normalisation help.

## Key terms

- **Computational graph:** A graph of operations from inputs to the loss.
- **Forward pass:** Computing outputs and the loss from inputs.
- **Backward pass (backpropagation):** Computing gradients by applying the chain rule backwards.
- **Automatic differentiation:** Software that records operations and computes gradients automatically.
- **ReLU:** The activation max(0, z).
