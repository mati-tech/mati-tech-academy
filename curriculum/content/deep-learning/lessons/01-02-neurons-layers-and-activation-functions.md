---
title: "Neurons, layers and activation functions"
module: 1
position: 2
minutes: 30
objectives:
  - Compute the output of a neuron and of a dense layer
  - Write a forward pass with matrix multiplication
  - Explain why activation functions must be non-linear
  - Choose between ReLU, sigmoid, tanh and softmax
skills: [neural-network-fundamentals]
sources:
  - title: "Dive into Deep Learning: Multilayer perceptrons"
    url: https://d2l.ai/chapter_multilayer-perceptrons/mlp.html
  - title: "PyTorch documentation: torch.nn (non-linear activations)"
    url: https://docs.pytorch.org/docs/stable/nn.html#non-linear-activations-weighted-sum-nonlinearity
---

## Why this matters

Every neural network, from a tiny classifier to a large language model, is built from the same few operations: multiply by weights, add biases, apply an activation. Computing them by hand once makes every architecture diagram readable and every shape error understandable.

## One neuron

A neuron with inputs x₁…xₙ, weights w₁…wₙ and bias b computes:

z = w₁x₁ + … + wₙxₙ + b,  output a = f(z)

where f is the activation function. With vectors: z = w · x + b.

## A layer and a batch

A **dense** (fully connected) layer has many neurons, each with its own weights. Stack their weight vectors as the columns of a matrix W (shape inputs × neurons), and a whole **batch** of examples X (shape examples × inputs) is processed in one matrix multiplication:

Z = X W + b,  A = f(Z)

```python
import numpy as np

rng = np.random.default_rng(0)
X = np.array([[0.5, 1.0, -1.5],        # 4 examples, 3 features each
              [2.0, 0.0, 0.5],
              [-1.0, -0.5, 1.0],
              [0.0, 1.5, 0.0]])

W1 = rng.normal(0, 0.5, size=(3, 5))   # layer 1: 3 inputs -> 5 neurons
b1 = np.zeros(5)
W2 = rng.normal(0, 0.5, size=(5, 2))   # layer 2: 5 inputs -> 2 outputs
b2 = np.zeros(2)

H = np.maximum(0, X @ W1 + b1)         # ReLU activation
out = H @ W2 + b2
print("hidden shape:", H.shape, " output shape:", out.shape)
print("parameters:", W1.size + b1.size + W2.size + b2.size)
print(out.round(3))
```

Output:

```text
hidden shape: (4, 5)  output shape: (4, 2)
parameters: 32
[[ 0.927 -0.141]
 [ 0.065 -0.02 ]
 [ 0.01  -0.005]
 [ 0.116  0.082]]
```

Shapes are the first thing to check: (4 × 3) @ (3 × 5) → (4 × 5), then (4 × 5) @ (5 × 2) → (4 × 2). Parameter count: 3·5 + 5 + 5·2 + 2 = 32. Large models have billions, but each layer is this same operation.

## Why non-linear activations

Without activations, two layers are just one linear function: X W₁ W₂ = X (W₁ W₂). Stacking layers would add nothing. A **non-linear** activation between layers lets the network bend and combine features, so it can represent curved decision boundaries and, with enough neurons, approximate almost any function (the "universal approximation" result).

## Common activations

```python
import numpy as np

z = np.array([-3.0, -1.0, 0.0, 1.0, 3.0])
relu = np.maximum(0, z)
sigmoid = 1 / (1 + np.exp(-z))
tanh = np.tanh(z)
for name, values in [("relu", relu), ("sigmoid", sigmoid), ("tanh", tanh)]:
    print(f"{name:8s}", values.round(3))

scores = np.array([2.0, 1.0, 0.1])
softmax = np.exp(scores - scores.max()) / np.exp(scores - scores.max()).sum()
print("softmax ", softmax.round(3), "sum =", softmax.sum().round(3))
```

Output:

```text
relu     [0. 0. 0. 1. 3.]
sigmoid  [0.047 0.269 0.5   0.731 0.953]
tanh     [-0.995 -0.762  0.     0.762  0.995]
softmax  [0.659 0.242 0.099] sum = 1.0
```

| Activation | Range | Typical use |
| --- | --- | --- |
| **ReLU** max(0, z) | 0 to ∞ | Default for hidden layers: simple, fast, gradients don't vanish for positive inputs |
| **GELU / SiLU** | Smooth ReLU-like | Transformers and modern CNNs |
| **Sigmoid** | 0 to 1 | Output for binary classification (probability) |
| **tanh** | −1 to 1 | Some recurrent networks |
| **Softmax** | Probabilities summing to 1 | Output for multi-class classification |
| None (linear) | Any | Output for regression |

Sigmoid and tanh in hidden layers saturate (flat regions with tiny gradients), which slows training in deep networks; that's why ReLU-family activations became standard.

## Common mistakes

- **Shape mismatches**: print `.shape` at every step.
- **No activation between layers**, making a deep network linear.
- **Softmax or sigmoid in hidden layers** by default.
- **Applying softmax and then a loss that expects raw scores** (lesson 2.2).

## Try it

1. How many parameters does a dense layer from 784 inputs to 128 neurons have?
2. Show numerically that two linear layers without activation equal one: compute `X @ W1 @ W2` and `X @ (W1 @ W2)` and compare with `np.allclose`.

Possible answers: 1. 784 × 128 + 128 = 100,480. 2. `np.allclose(X @ W1 @ W2, X @ (W1 @ W2))` returns `True`: matrix multiplication is associative, so the two layers collapse into one with weights W1 @ W2.

## Summary

- A neuron computes f(w · x + b); a dense layer computes f(XW + b) for a whole batch.
- Track shapes and parameter counts layer by layer.
- Non-linear activations make depth useful; ReLU-family for hidden layers, sigmoid or softmax for classification outputs, none for regression.

## Key terms

- **Dense layer:** A layer where every input connects to every neuron.
- **Batch:** A group of examples processed together.
- **Forward pass:** Computing outputs from inputs through the layers.
- **ReLU:** The activation max(0, z).
- **Saturation:** Regions where an activation is flat and gradients are tiny.
