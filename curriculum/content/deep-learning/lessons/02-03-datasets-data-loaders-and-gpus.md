---
title: "Datasets, data loaders and GPUs"
module: 2
position: 3
minutes: 30
objectives:
  - Wrap data in Dataset classes and load it in shuffled mini-batches
  - Write an epoch loop with training and validation data loaders
  - Train on a GPU when one is available
  - Save and load checkpoints and make runs reproducible
skills: [pytorch-training]
sources:
  - title: "PyTorch tutorial: Datasets and DataLoaders"
    url: https://docs.pytorch.org/tutorials/beginner/basics/data_tutorial.html
  - title: "PyTorch tutorial: Save and load the model"
    url: https://docs.pytorch.org/tutorials/beginner/basics/saveloadrun_tutorial.html
  - title: "PyTorch documentation: Reproducibility"
    url: https://docs.pytorch.org/docs/stable/notes/randomness.html
---

## Why this matters

Real datasets don't fit in one tensor: tens of thousands of images, millions of sentences. Training processes them in **mini-batches**, reshuffled every epoch, loaded and prepared in parallel while the GPU computes. PyTorch's `Dataset` and `DataLoader` handle this, and a standard epoch loop with checkpoints is what you'll use in every project from now on.

## Dataset and DataLoader

A `Dataset` knows how many examples there are and how to get one; a `DataLoader` batches and shuffles them:

```python
import torch
from torch.utils.data import DataLoader, Dataset, TensorDataset


class CSVDataset(Dataset):
    def __init__(self, features: torch.Tensor, labels: torch.Tensor):
        self.features, self.labels = features, labels

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        return self.features[idx], self.labels[idx]


# For tensors already in memory, TensorDataset does the same job:
train_ds = TensorDataset(X_train, y_train)
val_ds = TensorDataset(X_val, y_val)

train_loader = DataLoader(train_ds, batch_size=64, shuffle=True)
val_loader = DataLoader(val_ds, batch_size=256)
```

- **`shuffle=True`** for training (a different order each epoch), not for validation.
- **`batch_size`**: commonly 32–256; larger batches use more memory, often allow a larger learning rate.
- For images on disk, `__getitem__` opens one file and applies transforms (lesson 4.2); `num_workers=4` loads batches in parallel processes.
- Libraries provide ready-made datasets: `torchvision.datasets.FashionMNIST(root="data", train=True, download=True, transform=…)`.

## The epoch loop

```python
device = "cuda" if torch.cuda.is_available() else "cpu"
model = MLP(2, 32, 2).to(device)
loss_fn = torch.nn.CrossEntropyLoss()
optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)


def train_one_epoch():
    model.train()
    total = 0.0
    for xb, yb in train_loader:
        xb, yb = xb.to(device), yb.to(device)
        optimizer.zero_grad()
        loss = loss_fn(model(xb), yb)
        loss.backward()
        optimizer.step()
        total += loss.item() * len(xb)
    return total / len(train_loader.dataset)


@torch.no_grad()
def evaluate(loader):
    model.eval()
    total, correct = 0.0, 0
    for xb, yb in loader:
        xb, yb = xb.to(device), yb.to(device)
        logits = model(xb)
        total += loss_fn(logits, yb).item() * len(xb)
        correct += (logits.argmax(1) == yb).sum().item()
    n = len(loader.dataset)
    return total / n, correct / n


best = float("inf")
for epoch in range(1, 31):
    train_loss = train_one_epoch()
    val_loss, val_acc = evaluate(val_loader)
    print(f"epoch {epoch:2d}  train {train_loss:.3f}  val {val_loss:.3f}  acc {val_acc:.3f}")
    if val_loss < best:                                    # keep the best model
        best = val_loss
        torch.save({"model": model.state_dict(), "optimizer": optimizer.state_dict(),
                    "epoch": epoch, "val_loss": val_loss}, "best.pt")
```

Each epoch now makes many small updates (one per batch), which usually trains faster than one full-batch step. Losses are averaged weighted by batch size so the last, smaller batch counts correctly.

## GPUs

- Move the **model once** (`model.to(device)`) and **each batch** inside the loop.
- `nvidia-smi` shows GPU memory and use. "CUDA out of memory" means: smaller batch size, smaller model, or mixed precision.
- **Mixed precision** (`torch.autocast(device_type="cuda", dtype=torch.float16)` with a gradient scaler, or `bfloat16` on newer GPUs) roughly halves memory use and speeds up training on modern GPUs.
- Small models on small data (like the moons) are often as fast on a CPU; GPUs pay off for large models and images.

## Checkpoints

```python
checkpoint = torch.load("best.pt", map_location=device)
model.load_state_dict(checkpoint["model"])
optimizer.load_state_dict(checkpoint["optimizer"])    # to resume training
```

Save the `state_dict` (the weights), not the whole model object; keep the code that defines the model. Save the optimiser state if you want to resume training. Only load checkpoint files you trust: `torch.load` can execute code from malicious files (recent versions default to `weights_only=True`, which is safer).

## Reproducibility

```python
import random, numpy as np
random.seed(0); np.random.seed(0); torch.manual_seed(0)
```

Seeds make runs repeatable on the same hardware and software, though some GPU operations are still non-deterministic. Record versions, hyperparameters and seeds for every experiment (a simple CSV or a tracking tool such as MLflow or Weights & Biases).

## Common mistakes

- **Shuffling the validation set** (harmless but pointless) or **not shuffling the training set** (harmful).
- **Forgetting to move batches** to the device.
- **Averaging per-batch losses** without weighting by batch size.
- **Saving only the last epoch** instead of the best validation checkpoint.
- **Loading untrusted checkpoint files.**

## Try it

1. With 50,000 training examples and `batch_size=128`, how many optimiser steps happen per epoch?
2. Add early stopping to the loop: stop if the validation loss hasn't improved for 5 epochs.

Possible answers: 1. 50,000 / 128 = 390.6, so 391 steps (the last batch has 80 examples; `drop_last=True` would skip it). 2. Keep `patience = 0`; when the validation loss improves, save and reset `patience = 0`; otherwise `patience += 1`, and `break` when `patience >= 5`. Afterwards, load `best.pt`.

## Summary

- `Dataset` returns single examples; `DataLoader` batches and shuffles them.
- The epoch loop: train over batches, evaluate with `eval()`/`no_grad()`, keep the best checkpoint.
- Move the model and each batch to the GPU; use smaller batches or mixed precision when memory is short.
- Save `state_dict`s, load only trusted files, seed runs and record experiments.

## Key terms

- **Mini-batch:** A small subset of examples used for one update.
- **DataLoader:** PyTorch's batching and shuffling iterator.
- **state_dict:** A dictionary of a model's (or optimiser's) parameters.
- **Checkpoint:** A saved training state.
- **Mixed precision:** Training with lower-precision numbers to save memory and time.
