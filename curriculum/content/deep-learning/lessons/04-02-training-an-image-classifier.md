---
title: Training an image classifier
module: 4
position: 2
minutes: 35
objectives:
  - Load an image dataset with torchvision and split it correctly
  - Apply data augmentation to the training set only
  - Train and evaluate a CNN with a full training loop
  - Read a confusion matrix and inspect mistakes
skills: [computer-vision-dl, pytorch-training]
sources:
  - title: "PyTorch tutorial: Training a Classifier (CIFAR-10)"
    url: https://docs.pytorch.org/tutorials/beginner/blitz/cifar10_tutorial.html
  - title: "torchvision documentation: transforms v2"
    url: https://docs.pytorch.org/vision/stable/transforms.html
---

## Why this matters

This lesson puts modules 2–4 together: a real dataset, a CNN, augmentation, a training loop with validation and early stopping, and an honest evaluation. The same structure works for classifying X-rays, product defects or crop diseases; only the data and the model change.

## The dataset

CIFAR-10 has 60,000 colour images (32×32) in 10 classes (plane, car, bird, cat, deer, dog, frog, horse, ship, truck): 50,000 for training and 10,000 for testing. Your own images can use `torchvision.datasets.ImageFolder`, which reads a folder per class (`data/train/cat/...`, `data/train/dog/...`).

```python
import torch
from torch import nn
from torch.utils.data import DataLoader, random_split
from torchvision import datasets
from torchvision.transforms import v2

mean, std = (0.491, 0.482, 0.447), (0.247, 0.243, 0.262)    # CIFAR-10 training-set statistics

train_tf = v2.Compose([
    v2.ToImage(), v2.ToDtype(torch.float32, scale=True),
    v2.RandomCrop(32, padding=4),
    v2.RandomHorizontalFlip(),
    v2.Normalize(mean, std),
])
eval_tf = v2.Compose([v2.ToImage(), v2.ToDtype(torch.float32, scale=True), v2.Normalize(mean, std)])

full_train = datasets.CIFAR10("data", train=True, download=True, transform=train_tf)
test_set = datasets.CIFAR10("data", train=False, download=True, transform=eval_tf)

g = torch.Generator().manual_seed(0)
train_idx, val_idx = random_split(range(len(full_train)), [45_000, 5_000], generator=g)
train_set = torch.utils.data.Subset(full_train, train_idx.indices)
val_set = torch.utils.data.Subset(datasets.CIFAR10("data", train=True, transform=eval_tf), val_idx.indices)

train_loader = DataLoader(train_set, batch_size=128, shuffle=True, num_workers=2)
val_loader = DataLoader(val_set, batch_size=256)
test_loader = DataLoader(test_set, batch_size=256)
```

Note that the validation subset uses a second dataset object with `eval_tf`, so it is **not** augmented.

## Data augmentation

Augmentation creates varied versions of training images each epoch: random crops, flips, small rotations, colour changes. It's one of the strongest regularisers for vision. Rules:

- Only augment the **training** set.
- Only use changes that keep the label correct. Flipping a cat is fine; flipping the digit "6" vertically or a road sign with an arrow is not.

## The training loop

```python
device = "cuda" if torch.cuda.is_available() else "cpu"
model = SmallCNN().to(device)                  # from lesson 4.1
loss_fn = nn.CrossEntropyLoss()
epochs = 30
optimizer = torch.optim.AdamW(model.parameters(), lr=3e-3, weight_decay=5e-4)
scheduler = torch.optim.lr_scheduler.OneCycleLR(optimizer, max_lr=3e-3, total_steps=epochs * len(train_loader))

def evaluate(loader):
    model.eval()
    correct = total = 0
    with torch.no_grad():
        for xb, yb in loader:
            xb, yb = xb.to(device), yb.to(device)
            correct += (model(xb).argmax(1) == yb).sum().item()
            total += len(yb)
    return correct / total

best = 0.0
for epoch in range(epochs):
    model.train()
    for xb, yb in train_loader:
        xb, yb = xb.to(device), yb.to(device)
        optimizer.zero_grad()
        loss = loss_fn(model(xb), yb)
        loss.backward()
        optimizer.step()
        scheduler.step()
    val_acc = evaluate(val_loader)
    if val_acc > best:
        best = val_acc
        torch.save(model.state_dict(), "best.pt")
    print(f"epoch {epoch+1}: loss {loss.item():.3f}, val acc {val_acc:.3f}")

model.load_state_dict(torch.load("best.pt"))
print("test accuracy:", evaluate(test_loader))
```

What to expect: random guessing gives 10%. A small CNN like this usually reaches roughly 85–90% validation accuracy on CIFAR-10 after 30 epochs with augmentation; without augmentation it overfits sooner and ends several points lower. On a CPU, use fewer epochs or a subset; on a free Colab GPU an epoch takes seconds.

The test set is used **once**, at the very end, with the checkpoint chosen on validation accuracy.

## Beyond accuracy: the confusion matrix

```python
from sklearn.metrics import confusion_matrix, classification_report

model.eval()
preds, labels = [], []
with torch.no_grad():
    for xb, yb in test_loader:
        preds += model(xb.to(device)).argmax(1).cpu().tolist()
        labels += yb.tolist()
print(classification_report(labels, preds, target_names=test_set.classes))
print(confusion_matrix(labels, preds))
```

On CIFAR-10, cats and dogs are typically confused most often. **Look at the misclassified images**: you often find mislabelled data, genuinely ambiguous images, or a pattern (for example all dark photos fail) that tells you what data to collect next.

## Common mistakes

- **Augmenting the validation or test set**, which makes evaluation noisy and unrepresentative.
- **Label-changing augmentation**, such as flipping text or arrows.
- **Choosing the epoch or hyperparameters using the test set.**
- **Reporting only overall accuracy** for imbalanced classes; show per-class recall and the confusion matrix.

## Try it

1. You're classifying photos of handwritten digits. Which augmentations are safe: horizontal flip, small rotation (±10°), random crop, colour jitter?
2. Your training accuracy is 99% and validation 75%, with no augmentation. Name two changes.

Possible answers: 1. Small rotations and small crops/shifts are safe; colour jitter is harmless (mostly irrelevant for grey digits). Horizontal flips are not safe: they turn some digits into non-digits or different shapes. 2. Add augmentation (crops, flips if label-safe), add weight decay or dropout, use early stopping, or use transfer learning from a pretrained model.

## Summary

- Split into train/validation/test; normalise with training statistics; augment only training data, with label-safe changes.
- A complete loop: train, evaluate on validation each epoch, keep the best checkpoint, test once.
- Use the confusion matrix and look at mistakes to decide what to improve.

## Key terms

- **Data augmentation:** Randomly transforming training examples to increase variety.
- **ImageFolder:** A torchvision dataset that reads one folder per class.
- **Checkpoint:** Saved model weights, such as the best epoch so far.
- **Confusion matrix:** A table of true classes against predicted classes.
