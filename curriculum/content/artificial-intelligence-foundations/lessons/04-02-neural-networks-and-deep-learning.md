---
title: Neural networks and deep learning
module: 4
position: 2
minutes: 45
objectives:
  - Explain neurons, layers and backpropagation
  - Train a small network
  - Describe deep learning architectures
skills: [ai-learning-methods]
sources:
  - title: "Rumelhart, Hinton and Williams: Learning representations by back-propagating errors (Nature, 1986)"
    url: https://doi.org/10.1038/323533a0
  - title: "Goodfellow, Bengio and Courville: Deep Learning (free online)"
    url: https://www.deeplearningbook.org/
  - title: "LeCun, Bengio and Hinton: Deep learning (Nature, 2015)"
    url: https://doi.org/10.1038/nature14539
---

## Why this matters

Neural networks are behind image recognition, speech recognition, machine translation and large language models. They learn their own features from raw data instead of relying on hand-designed ones, and they scale: more data and compute keep improving them in ways earlier methods didn't. Underneath, the idea is simple enough to implement in a page of code: layers of weighted sums and non-linear functions, trained by following the gradient of the error. Understanding that core demystifies "deep learning".

## Neurons and layers

- A **neuron** computes a weighted sum of its inputs plus a bias, then applies an **activation function** (ReLU, sigmoid, tanh).
- A **layer** is many neurons in parallel; a **multilayer perceptron (MLP)** stacks layers. Without non-linear activations, stacked layers would collapse into one linear function.
- **Training**: compute predictions (forward pass), measure the **loss**, compute gradients of the loss with respect to every weight with **backpropagation** (the chain rule applied backwards, popularised by Rumelhart, Hinton and Williams in 1986), and update weights by **gradient descent**.

## A network from scratch

The example trains a tiny network with one hidden layer in NumPy on a problem a linear model can't solve (points in two interleaved half-moons), implementing the forward pass, backpropagation and gradient descent by hand, and compares it with logistic regression:

```python
import numpy as np
from sklearn.datasets import make_moons
from sklearn.linear_model import LogisticRegression
X, y = make_moons(n_samples=600, noise=0.2, random_state=0)
X_tr, X_te, y_tr, y_te = X[:450], X[450:], y[:450], y[450:]
rng = np.random.default_rng(0)
W1 = rng.normal(0, 1, (2, 16)); b1 = np.zeros(16); W2 = rng.normal(0, 1, (16, 1)); b2 = np.zeros(1)
sigmoid = lambda z: 1 / (1 + np.exp(-z))
def forward(X):
    h = np.maximum(0, X @ W1 + b1)                       # hidden layer with ReLU
    return h, sigmoid(h @ W2 + b2).ravel()              # output probability
lr = 0.5
for epoch in range(2001):
    h, p = forward(X_tr)
    loss = -np.mean(y_tr * np.log(p + 1e-9) + (1 - y_tr) * np.log(1 - p + 1e-9))   # cross-entropy
    d_out = (p - y_tr)[:, None] / len(y_tr)              # gradient at the output (sigmoid + cross-entropy)
    dW2 = h.T @ d_out; db2 = d_out.sum(0)
    d_h = (d_out @ W2.T) * (h > 0)                       # backpropagate through ReLU
    dW1 = X_tr.T @ d_h; db1 = d_h.sum(0)
    W1 -= lr * dW1; b1 -= lr * db1; W2 -= lr * dW2; b2 -= lr * db2
    if epoch in (0, 100, 500, 2000):
        acc = ((forward(X_te)[1] > 0.5) == y_te).mean()
        print(f"epoch {epoch:4d}: training loss {loss:.3f}, test accuracy {acc:.3f}")
lin = LogisticRegression().fit(X_tr, y_tr)
print(f"logistic regression (a single linear neuron): test accuracy {lin.score(X_te, y_te):.3f}")
print(f"network parameters: {W1.size + b1.size + W2.size + b2.size}")
```

```text
epoch    0: training loss 1.061, test accuracy 0.627
epoch  100: training loss 0.206, test accuracy 0.940
epoch  500: training loss 0.088, test accuracy 0.967
epoch 2000: training loss 0.059, test accuracy 0.960
logistic regression (a single linear neuron): test accuracy 0.900
network parameters: 65
```

At the start the network guesses; as gradient descent lowers the loss, test accuracy rises to about 96%, clearly above the linear model's 90%, which can only draw a straight boundary through the curved moons. Sixteen hidden ReLU units are enough to bend the boundary around them. Frameworks such as PyTorch and JAX compute the same gradients automatically (**autodiff**) for networks with billions of parameters, on GPUs.

## Deep learning architectures

- **Convolutional neural networks (CNNs)**: share small filters across an image; standard for vision for a decade (ImageNet 2012 was the breakthrough).
- **Recurrent networks (RNNs, LSTMs)**: process sequences step by step; largely replaced by transformers.
- **Transformers** (2017): **attention** lets every position look at every other; the basis of large language models and increasingly of vision and audio models (lesson 5.1).
- **Diffusion models**: generate images and audio by learning to remove noise step by step.
- **Embeddings**: networks map items (words, images, products) to vectors where similar things are close, used for search and recommendation.

Practical ingredients: large datasets, data augmentation, regularisation (dropout, weight decay), normalisation layers, adaptive optimisers (Adam), careful learning rates, GPUs, and **transfer learning** (fine-tuning a pre-trained model instead of training from scratch).

## Common mistakes

- **Training from scratch** when a pre-trained model would do.
- **Too little data** for a large network (overfitting).
- **Wrong learning rate** (divergence or no progress).
- **Unscaled inputs.**
- **Treating networks as infallible**: they can be confidently wrong on unusual inputs.

## Try it

Why can't logistic regression separate the two moons, while a network with one hidden layer can?

Possible answer: logistic regression computes a weighted sum of the two inputs and thresholds it, so its decision boundary is a straight line, and no straight line separates the interleaved moons. The hidden layer's ReLU units each compute a different linear function and cut it at zero; the output combines these pieces, producing a piecewise-linear, curved boundary that can wrap around each moon. With enough hidden units, such networks can approximate any reasonable boundary.

## Summary

- Neural networks stack layers of weighted sums and non-linear activations, trained by backpropagation and gradient descent.
- Hidden layers let networks learn non-linear boundaries and features that linear models can't.
- CNNs, transformers, diffusion models and embeddings are the main deep learning families; pre-training and transfer learning make them practical.

## Key terms

- **Neuron:** A unit computing a weighted sum and an activation.
- **Activation function:** A non-linear function such as ReLU or sigmoid.
- **Backpropagation:** Computing gradients layer by layer with the chain rule.
- **Gradient descent:** Updating parameters against the gradient of the loss.
- **Transfer learning:** Adapting a model trained on one task to another.
