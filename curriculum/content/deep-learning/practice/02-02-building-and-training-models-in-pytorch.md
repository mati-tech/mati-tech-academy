---
title: Your first PyTorch model
kind: homework
submit: [link, text]
points: 20
minutes: 120
---

## Task

Train a fully connected classifier on Fashion-MNIST (`torchvision.datasets.FashionMNIST`) in PyTorch. A free Colab GPU works well; a CPU is fine for a few epochs.

1. Split the 60,000 training images into 54,000 for training and 6,000 for validation; keep the test set aside.
2. Write an `nn.Module` with two hidden layers (for example 256 and 128 units, ReLU).
3. Write the training loop yourself (no `Trainer` libraries): `zero_grad`, forward, loss, `backward`, `step`; switch between `model.train()` and `model.eval()`.
4. Train for 10 epochs with Adam (lr 1e-3) and print training loss and validation accuracy per epoch.
5. Save the weights with the best validation accuracy, reload them and report test accuracy once.
6. Show the initial loss before training and explain why it is close to ln(10).

## What to hand in

A link to your notebook and a text answer with the per-epoch log, the test accuracy and your explanation for step 6.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct split, model and data loaders | 5 |
| Correct training loop with train/eval modes | 6 |
| Best checkpoint saved and test used only once | 4 |
| Initial loss explained | 3 |
| Clear code and log | 2 |
