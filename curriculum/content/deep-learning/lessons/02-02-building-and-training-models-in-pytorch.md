---
title: Building and training models in PyTorch
module: 2
position: 2
minutes: 35
objectives:
  - Define models with nn.Module and nn.Sequential
  - Choose the right loss function for the task
  - Write a training loop with an optimiser
  - Validate the model and switch between training and evaluation modes
skills: [pytorch-training]
sources:
  - title: "PyTorch tutorial: Build the neural network"
    url: https://docs.pytorch.org/tutorials/beginner/basics/buildmodel_tutorial.html
  - title: "PyTorch tutorial: Optimizing model parameters"
    url: https://docs.pytorch.org/tutorials/beginner/basics/optimization_tutorial.html
  - title: "PyTorch documentation: CrossEntropyLoss"
    url: https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html
---

## Why this matters

Almost every PyTorch project, from a student exercise to a large research model, has the same skeleton: a model class, a loss, an optimiser and a loop that alternates training and validation. Once you can write that skeleton confidently, every new architecture is just a different model class.

## Defining a model

```python
import torch
from torch import nn


class MLP(nn.Module):
    def __init__(self, n_inputs: int, n_hidden: int, n_classes: int):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(n_inputs, n_hidden),
            nn.ReLU(),
            nn.Linear(n_hidden, n_hidden),
            nn.ReLU(),
            nn.Linear(n_hidden, n_classes),     # raw scores ("logits"), no softmax
        )

    def forward(self, x):
        return self.net(x)


model = MLP(n_inputs=2, n_hidden=32, n_classes=2)
print(model)
print(sum(p.numel() for p in model.parameters()), "parameters")
```

- Layers created in `__init__` (such as `nn.Linear`) register their weights automatically; `model.parameters()` returns them all.
- `forward` defines the computation; call the model as `model(x)`, not `model.forward(x)`.
- The model above has 2·32 + 32 + 32·32 + 32 + 32·2 + 2 = 1,218 parameters.

## Losses

| Task | Output layer | Loss |
| --- | --- | --- |
| Multi-class classification | `n_classes` logits | `nn.CrossEntropyLoss()` (applies log-softmax itself; targets are class indices) |
| Binary classification | 1 logit | `nn.BCEWithLogitsLoss()` (applies sigmoid itself; targets are 0.0/1.0 floats) |
| Regression | 1 (or more) values | `nn.MSELoss()` or `nn.L1Loss()` / `nn.HuberLoss()` |

These losses take **raw scores**: adding your own softmax or sigmoid before them is a classic bug that makes training slower and less stable.

## The training loop

Using the moons data from lesson 1.3, now in PyTorch:

```python
import torch
from torch import nn
from sklearn.datasets import make_moons
from sklearn.model_selection import train_test_split

torch.manual_seed(0)
X, y = make_moons(n_samples=1000, noise=0.2, random_state=0)
X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=0)
X_train, X_val = torch.tensor(X_train, dtype=torch.float32), torch.tensor(X_val, dtype=torch.float32)
y_train, y_val = torch.tensor(y_train), torch.tensor(y_val)          # int64 class indices

model = MLP(2, 32, 2)
loss_fn = nn.CrossEntropyLoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.01)

for epoch in range(1, 201):
    model.train()                          # training mode (matters for dropout/batch norm)
    optimizer.zero_grad()                  # 1. reset gradients
    logits = model(X_train)                # 2. forward pass
    loss = loss_fn(logits, y_train)        # 3. loss
    loss.backward()                        # 4. backpropagation
    optimizer.step()                       # 5. update parameters

    if epoch % 50 == 0:
        model.eval()                       # evaluation mode
        with torch.no_grad():
            val_logits = model(X_val)
            val_loss = loss_fn(val_logits, y_val).item()
            val_acc = (val_logits.argmax(dim=1) == y_val).float().mean().item()
        print(f"epoch {epoch:3d}  train loss {loss.item():.3f}  val loss {val_loss:.3f}  val acc {val_acc:.3f}")
```

You should see the training loss fall from about 0.69 (random guessing between two classes is ln 2 ≈ 0.69) and the validation accuracy rise well above the linear baseline, similar to the NumPy network in lesson 1.3. The five numbered lines are the whole of training; everything else is bookkeeping.

## Making predictions

```python
model.eval()
with torch.no_grad():
    probs = torch.softmax(model(X_val[:5]), dim=1)   # probabilities, for display or thresholds
    preds = probs.argmax(dim=1)
```

Apply softmax only when you need probabilities; the loss already handles it during training.

## train() and eval()

`model.train()` and `model.eval()` don't train or evaluate anything by themselves: they switch layers such as **dropout** and **batch normalisation** (module 3) between their training and inference behaviour. Forgetting `model.eval()` during validation gives noisy, wrong results for models with those layers.

## Common mistakes

- **Softmax before `CrossEntropyLoss`**, or sigmoid before `BCEWithLogitsLoss`.
- **Wrong target types**: `CrossEntropyLoss` wants integer class indices (shape `[batch]`), `BCEWithLogitsLoss` wants floats (shape matching the logits).
- **Forgetting `zero_grad()`.**
- **Validating without `eval()` and `no_grad()`.**
- **Calling `model.forward(x)`** instead of `model(x)` (skips PyTorch's hooks).

## Try it

1. Change the model to a single output and train it with `BCEWithLogitsLoss`. What must change in the targets and in computing accuracy?
2. Count the parameters of `MLP(784, 128, 10)` by hand, then check with the code.

Possible answers: 1. The last layer becomes `nn.Linear(n_hidden, 1)`; targets become `y_train.float().unsqueeze(1)` (shape `[batch, 1]`); predictions are `(logits > 0)` (equivalent to probability > 0.5), compared with the float targets. 2. 784·128 + 128 + 128·128 + 128 + 128·10 + 10 = 100,480 + 16,512 + 1,290 = 118,282.

## Summary

- Models subclass `nn.Module`: layers in `__init__`, computation in `forward`.
- Use `CrossEntropyLoss` (logits, class indices), `BCEWithLogitsLoss` (one logit, float targets) or `MSELoss`.
- The loop: `zero_grad`, forward, loss, `backward`, `step`; validate with `eval()` and `no_grad()`.

## Key terms

- **nn.Module:** The base class for PyTorch models and layers.
- **Logits:** Raw, unnormalised output scores.
- **Optimiser:** An object that updates parameters from their gradients (SGD, Adam).
- **Training loop:** The repeated cycle of forward pass, loss, backward pass and update.
- **Validation set:** Data held out to monitor generalisation during training.
