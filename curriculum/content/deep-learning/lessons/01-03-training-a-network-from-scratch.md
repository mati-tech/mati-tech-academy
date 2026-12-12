---
title: Training a network from scratch
module: 1
position: 3
minutes: 35
objectives:
  - Implement the forward pass, loss and backpropagation of a two-layer network in NumPy
  - Train it with gradient descent on a non-linear problem
  - Compare it with a linear baseline
  - Recognise overfitting from train and test accuracy
skills: [neural-network-fundamentals]
sources:
  - title: "Dive into Deep Learning: Forward propagation, backward propagation and computational graphs"
    url: https://d2l.ai/chapter_multilayer-perceptrons/backprop.html
  - title: "scikit-learn: make_moons"
    url: https://scikit-learn.org/stable/modules/generated/sklearn.datasets.make_moons.html
---

## Why this matters

Frameworks compute gradients for you, which is wonderful until training goes wrong and you don't know why. Writing one complete training loop by hand, about 30 lines, shows exactly what `loss.backward()` and `optimizer.step()` do in the next module. (The Mathematics for ML course did this for a single neuron; here we use matrices for a whole layer and a batch.)

## The problem

Two interleaving half-moons: points from two classes that no straight line can separate. A logistic regression (a linear model) reaches about 87% test accuracy on this data. Can a small network do better?

## The network

- Input: 2 features.
- Hidden layer: 16 neurons with ReLU.
- Output: 1 neuron with sigmoid, giving P(class 1).
- Loss: binary cross-entropy.

## Backpropagation for this network

With n examples, output p and labels y, the chain rule gives (as in the Mathematics for ML course, lesson 6.1, now with matrices):

- dL/d(output score) = (p − y) / n  (sigmoid and cross-entropy combine neatly)
- dL/dW2 = hᵀ · d_out, dL/db2 = sum of d_out
- d_h = d_out · W2ᵀ, then multiplied by ReLU's derivative (1 where z1 > 0, else 0)
- dL/dW1 = Xᵀ · d_h, dL/db1 = sum of d_h

## The code

```python
import numpy as np
from sklearn.datasets import make_moons
from sklearn.model_selection import train_test_split

X, y = make_moons(n_samples=600, noise=0.2, random_state=0)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=0)
y_train = y_train.reshape(-1, 1)

rng = np.random.default_rng(0)
hidden = 16
W1 = rng.normal(0, 1 / np.sqrt(2), (2, hidden)); b1 = np.zeros(hidden)
W2 = rng.normal(0, 1 / np.sqrt(hidden), (hidden, 1)); b2 = np.zeros(1)

def sigmoid(z):
    return 1 / (1 + np.exp(-z))

lr = 0.5
for epoch in range(2001):
    z1 = X_train @ W1 + b1
    h = np.maximum(0, z1)
    p = sigmoid(h @ W2 + b2)
    loss = -np.mean(y_train * np.log(p + 1e-12) + (1 - y_train) * np.log(1 - p + 1e-12))
    n = len(X_train)
    d_out = (p - y_train) / n
    dW2 = h.T @ d_out;  db2 = d_out.sum(axis=0)
    d_h = d_out @ W2.T * (z1 > 0)
    dW1 = X_train.T @ d_h;  db1 = d_h.sum(axis=0)
    W1 -= lr * dW1; b1 -= lr * db1; W2 -= lr * dW2; b2 -= lr * db2
    if epoch % 500 == 0:
        acc = np.mean((p > 0.5) == y_train)
        print(f"epoch {epoch:4d}  loss {loss:.4f}  train accuracy {acc:.3f}")

p_test = sigmoid(np.maximum(0, X_test @ W1 + b1) @ W2 + b2)
print(f"test accuracy: {np.mean((p_test.ravel() > 0.5) == y_test):.3f}")
```

Output:

```text
epoch    0  loss 0.6779  train accuracy 0.571
epoch  500  loss 0.1401  train accuracy 0.949
epoch 1000  loss 0.0624  train accuracy 0.980
epoch 1500  loss 0.0487  train accuracy 0.984
epoch 2000  loss 0.0426  train accuracy 0.987
test accuracy: 0.933
```

## Reading the results

- The loss falls steadily and training accuracy rises to about 99%: the network has learned the curved boundary.
- Test accuracy is about 93%, clearly better than the 87% of the linear baseline: the hidden layer's non-linearity matters.
- The gap between training (98.7%) and test (93.3%) accuracy is **overfitting**: the network starts fitting the noise in the training points. Module 3 shows how to reduce it (more data, regularisation, early stopping).

Details worth noticing:

- **Initialisation:** weights start small and random, scaled by 1/√(inputs) (lesson 3.2). All-zero weights would make every hidden neuron identical forever.
- **Vectorised:** every operation handles all 450 training examples at once with matrix products, no Python loops over examples.
- **`+ 1e-12`** inside the logs avoids log(0).
- Each **epoch** here is one full pass over the training data with a single gradient step (full-batch gradient descent). Real training uses mini-batches (lesson 2.3).

## Common mistakes

- **Wrong shapes**, especially `y` as shape (n,) instead of (n, 1), which silently broadcasts into an (n, n) matrix.
- **Forgetting the activation's derivative** in the backward pass.
- **Measuring only training accuracy.**
- **A learning rate that's too high**, giving `nan` losses.

## Try it

1. Change `hidden` to 2, then to 64. What happens to train and test accuracy?
2. Remove the ReLU (use `h = z1`, and drop `* (z1 > 0)` in the backward pass). What test accuracy do you get, and why?

Possible answers (with this seed): 1. With 2 hidden neurons, test accuracy drops to 86%, about the linear baseline: too little capacity. With 64, training accuracy reaches 99.6% and test accuracy 94.7%: more capacity helped here, but the train–test gap is still there, and with less data a bigger network would overfit more. 2. Test accuracy falls to 86%, the logistic regression level: without a non-linearity, the two layers are one linear model.

## Summary

- A training loop is: forward pass, loss, backward pass (chain rule with matrices), parameter update, repeat.
- A hidden layer with ReLU learns non-linear boundaries that a linear model can't.
- Compare against a baseline, and watch the gap between training and test results.

## Key terms

- **Backpropagation:** Computing all gradients by applying the chain rule backwards through layers.
- **Epoch:** One pass over the training data.
- **Full-batch gradient descent:** Using all training examples for each update.
- **Overfitting:** Fitting training data better than new data.
- **Initialisation:** The starting values of the weights.
