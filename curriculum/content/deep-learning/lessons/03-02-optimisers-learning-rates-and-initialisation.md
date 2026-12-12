---
title: "Optimisers, learning rates and initialisation"
module: 3
position: 2
minutes: 30
objectives:
  - Choose between SGD with momentum, Adam and AdamW
  - Find a good learning rate and use schedules with warm-up
  - Explain why initialisation matters and what PyTorch does by default
  - Use gradient clipping
skills: [pytorch-training]
sources:
  - title: "PyTorch documentation: torch.optim"
    url: https://docs.pytorch.org/docs/stable/optim.html
  - title: "Loshchilov and Hutter (2017): Decoupled Weight Decay Regularization (AdamW)"
    url: https://arxiv.org/abs/1711.05101
  - title: "He et al. (2015): Delving Deep into Rectifiers (He initialisation)"
    url: https://arxiv.org/abs/1502.01852
---

## Why this matters

The same model can train in minutes or not at all depending on the optimiser, the learning rate and how the weights start. These choices are usually the first things to check when a network won't learn. The good news: a few defaults work for most problems.

## Optimisers

| Optimiser | When | Typical learning rate |
| --- | --- | --- |
| **SGD with momentum** (`torch.optim.SGD(params, lr=0.1, momentum=0.9)`) | Classic choice for CNNs on images; often generalises very well with a schedule | 0.01–0.1 |
| **Adam** | Fast, robust default for most problems | around 1e-3 |
| **AdamW** | Adam with correct weight decay; standard for transformers and a good general default | 1e-4 to 1e-3 (smaller for fine-tuning, such as 2e-5) |

The Mathematics for ML course (lesson 6.2) showed how momentum and Adam work. In practice: **start with AdamW**, and try SGD with momentum for image models if you have time to tune it.

## The learning rate

The learning rate is the most important hyperparameter:

- **Too high:** the loss jumps around or becomes `nan`.
- **Too low:** the loss falls very slowly; training seems stuck.
- **About right:** a steady fall, fast at first.

Try values spaced by factors of about 3 (1e-4, 3e-4, 1e-3, 3e-3) for a few epochs and compare loss curves. A **learning-rate range test** (increase the rate every batch for one epoch and plot loss against rate) quickly shows where the loss falls fastest before it explodes.

## Schedules and warm-up

Large steps help early; small steps help settle at the end. Schedules change the rate during training:

```python
optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=0.01)
scheduler = torch.optim.lr_scheduler.OneCycleLR(
    optimizer, max_lr=1e-3, total_steps=epochs * len(train_loader))

for epoch in range(epochs):
    for xb, yb in train_loader:
        ...                      # zero_grad, forward, loss, backward
        optimizer.step()
        scheduler.step()         # this scheduler steps once per batch
```

- **Cosine decay** (`CosineAnnealingLR`) smoothly lowers the rate to near zero.
- **Step decay** (`StepLR`) divides it by 10 every few epochs.
- **Warm-up** (part of `OneCycleLR`, or `LinearLR` chained before cosine) starts small and increases over the first steps, which stabilises training of large models and transformers.
- **`ReduceLROnPlateau`** lowers it when the validation loss stops improving (call `scheduler.step(val_loss)` once per epoch).

Check each scheduler's documentation for whether it steps per batch or per epoch.

## Initialisation

If weights start too large, activations and gradients explode through the layers; too small, and they vanish. Good schemes scale random weights by the number of inputs:

- **He (Kaiming) initialisation** for ReLU networks: variance 2 / fan_in.
- **Xavier (Glorot)** for tanh/sigmoid: variance about 1 / fan_in (or 2 / (fan_in + fan_out)).

PyTorch's layers already use sensible defaults (`nn.Linear` and `nn.Conv2d` use a Kaiming-uniform scheme), so you rarely need to change them. With **pretrained models**, initialisation is the pretrained weights themselves, which is why fine-tuning works so well (lesson 4.3).

## Gradient clipping

Occasional huge gradients (common in recurrent networks and transformers) can wreck training in one step. Clip the total gradient size before the update:

```python
loss.backward()
torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
optimizer.step()
```

## Common mistakes

- **Copying a learning rate** from a different optimiser or model size.
- **Calling `scheduler.step()` at the wrong frequency.**
- **Fine-tuning a pretrained model with a large learning rate**, destroying what it learned.
- **Ignoring `nan` losses** instead of lowering the rate or clipping gradients.

## Try it

1. The loss goes 2.3, 2.1, 5.8, 47.0, nan in the first steps. What do you change first?
2. You fine-tune a pretrained transformer with AdamW and lr=1e-3; accuracy drops below what the pretrained model achieved without training. Why, and what rate would you try?

Possible answers: 1. Lower the learning rate (for example by 10×); also consider warm-up and gradient clipping. 2. The rate is too high for fine-tuning: large updates overwrite the pretrained knowledge. Try around 2e-5 to 5e-5 with warm-up.

## Summary

- AdamW is a robust default; SGD with momentum is strong for vision with tuning.
- The learning rate matters most: compare a few values, then use a schedule (cosine, one-cycle, step) with warm-up for large models.
- PyTorch's default initialisation is sensible; pretrained weights are the best start.
- Clip gradients when training is unstable.

## Key terms

- **Optimiser:** The algorithm that updates parameters from gradients.
- **Learning-rate schedule:** A rule for changing the learning rate during training.
- **Warm-up:** Starting with a small learning rate and increasing it.
- **He / Xavier initialisation:** Weight scaling schemes that keep signals stable through layers.
- **Gradient clipping:** Limiting the size of gradients before an update.
