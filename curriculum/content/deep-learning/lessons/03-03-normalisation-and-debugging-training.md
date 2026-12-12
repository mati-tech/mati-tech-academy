---
title: Normalisation and debugging training
module: 3
position: 3
minutes: 30
objectives:
  - Normalise inputs and use batch and layer normalisation
  - Use residual connections in deeper networks
  - Follow a checklist when a model won't learn
  - Overfit a tiny batch as a sanity check
skills: [pytorch-training]
sources:
  - title: "PyTorch documentation: BatchNorm2d and LayerNorm"
    url: https://docs.pytorch.org/docs/stable/generated/torch.nn.BatchNorm2d.html
  - title: "Andrej Karpathy: A Recipe for Training Neural Networks"
    url: https://karpathy.github.io/2019/04/25/recipe/
  - title: "He et al. (2015): Deep Residual Learning for Image Recognition"
    url: https://arxiv.org/abs/1512.03385
---

## Why this matters

Training deep networks fails silently more often than loudly: no error message, just a loss that won't fall, or accuracy stuck at chance. Normalisation and residual connections make deep networks trainable at all, and a systematic debugging routine finds the bugs that remain.

## Normalise the inputs

Scale input features to similar ranges: standardise tabular features (mean 0, standard deviation 1, computed on the **training** set only), and for images scale pixels to [0, 1] and normalise each channel with the training set's (or the pretrained model's) mean and standard deviation. Unscaled inputs make optimisation slow or unstable (Mathematics for ML, lesson 2.3).

## Normalisation layers

- **Batch normalisation** (`nn.BatchNorm1d/2d`) normalises each feature over the batch, then applies a learned scale and shift. It speeds up and stabilises CNN training. It behaves differently in training (batch statistics) and evaluation (running averages), another reason for `model.eval()`. It works poorly with very small batches.
- **Layer normalisation** (`nn.LayerNorm`) normalises over the features of each example, independent of batch size; it's standard in transformers.

```python
nn.Sequential(
    nn.Conv2d(3, 32, kernel_size=3, padding=1),
    nn.BatchNorm2d(32),
    nn.ReLU(),
)
```

## Residual connections

Very deep plain networks are hard to train: gradients weaken as they pass through many layers. A **residual connection** adds a block's input to its output, `out = x + block(x)`, so information and gradients can flow straight through. Residual networks (ResNets) made networks with 50–150 layers trainable, and transformers use residual connections around every block.

```python
class ResidualBlock(nn.Module):
    def __init__(self, dim):
        super().__init__()
        self.block = nn.Sequential(nn.LayerNorm(dim), nn.Linear(dim, dim), nn.GELU(), nn.Linear(dim, dim))

    def forward(self, x):
        return x + self.block(x)
```

## When a model won't learn: a checklist

1. **Check the data.** Look at a few batches: images and labels match? Labels in the right format and range? Augmentations sensible? Train/validation split leak-free?
2. **Check the initial loss.** For C balanced classes, it should be about ln(C) (0.69 for 2, 2.30 for 10). Much higher means a bug (for example softmax applied twice, or wrong targets).
3. **Overfit a tiny batch.** Train on 10–50 examples for a few hundred steps: the loss should go almost to 0. If it can't, the bug is in the model, loss or training loop, not in "needs more data".
4. **Check the basics in the loop:** `zero_grad()` called, `model.train()`/`eval()` set, data and model on the same device, the right loss for the output type.
5. **Tune the learning rate** (lesson 3.2).
6. **Start simple**, then add complexity: a small model and no augmentation first, then grow.
7. **Compare with a baseline** (a linear model, or a known architecture with published results).
8. **Monitor more than the loss:** gradient norms, the share of dead ReLUs, predictions on a fixed set of examples, and the confusion matrix.

```python
xb, yb = next(iter(train_loader))
xb, yb = xb[:32].to(device), yb[:32].to(device)
for step in range(300):
    optimizer.zero_grad()
    loss = loss_fn(model(xb), yb)
    loss.backward()
    optimizer.step()
print("loss on the tiny batch:", loss.item())     # should be close to 0
```

## Common mistakes

- **Normalisation statistics computed on all data**, leaking information from the validation and test sets.
- **Batch norm with batch size 1 or 2.**
- **Debugging with the full dataset and model**, where each experiment takes hours.
- **Changing several things at once.**

## Try it

1. A 10-class model starts with a loss of 9.5. Is that plausible? What might be wrong?
2. Your model reaches 10% accuracy on a balanced 10-class dataset and stays there. Name three checks.

Possible answers: 1. No: the expected start is about ln(10) ≈ 2.30. Possible causes: very large initial outputs (bad initialisation or unnormalised inputs), labels in the wrong format, or a softmax applied before `CrossEntropyLoss` combined with other errors. 2. That's chance level. Check that labels match the inputs (look at examples), try to overfit a tiny batch, and check the learning rate, `zero_grad()` and that the optimiser received `model.parameters()`.

## Summary

- Normalise inputs using training-set statistics; use batch norm in CNNs and layer norm in transformers.
- Residual connections let very deep networks train.
- Debug systematically: data, initial loss, overfit a tiny batch, loop basics, learning rate, simple first, baselines, richer monitoring.

## Key terms

- **Batch normalisation:** Normalising activations over a batch, with learned scale and shift.
- **Layer normalisation:** Normalising over the features of each example.
- **Residual connection:** Adding a block's input to its output.
- **Sanity check:** A quick test that catches obvious bugs.
- **Dead ReLU:** A neuron whose input is always negative, so it never activates or learns.
