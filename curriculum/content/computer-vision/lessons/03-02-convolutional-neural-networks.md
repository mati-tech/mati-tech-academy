---
title: Convolutional neural networks
module: 3
position: 2
minutes: 40
objectives:
  - Explain convolution, pooling and receptive fields
  - Compute output shapes and parameter counts
  - Describe how a CNN is trained
skills: [visual-recognition-models]
sources:
  - title: "Stanford CS231n: Convolutional networks"
    url: https://cs231n.github.io/convolutional-networks/
  - title: "He et al. (2016): Deep residual learning for image recognition"
    url: https://arxiv.org/abs/1512.03385
  - title: "PyTorch: Training a classifier (CIFAR-10 tutorial)"
    url: https://pytorch.org/tutorials/beginner/blitz/cifar10_tutorial.html
---

## Why this matters

Since AlexNet won the ImageNet competition by a large margin in 2012, convolutional neural networks have driven most progress in vision: classification, detection, segmentation, medical imaging, self-driving perception. Vision transformers now compete with them, but CNNs remain everywhere (especially on phones and edge devices), and the ideas they introduced (local filters, weight sharing, hierarchies of features) underlie modern architectures too.

## Building blocks

- **Convolutional layer**: `C_out` learned kernels of size `k × k × C_in`, plus biases. Parameters: `(k·k·C_in + 1)·C_out`. **Weight sharing** (the same kernel everywhere) makes CNNs efficient and translation-equivariant.
- **Stride** and **padding**: output size = `floor((W + 2P − K) / S) + 1`.
- **Activation**: ReLU (`max(0, x)`) after each convolution.
- **Pooling**: max or average over 2 × 2 windows to reduce resolution; or strided convolutions.
- **Batch normalisation**: stabilises and speeds training.
- **Residual connections** (ResNet): `output = F(x) + x`, which made very deep networks trainable.
- **Global average pooling + fully connected layer**: turns feature maps into class scores; **softmax** turns scores into probabilities.
- **Receptive field**: the input region affecting one output unit; it grows with depth, so deep units "see" whole objects.

## Shapes and parameters

```python
layers = [  # (name, type, out_channels, kernel, stride, padding)
    ("conv1", "conv", 32, 3, 1, 1), ("pool1", "pool", None, 2, 2, 0),
    ("conv2", "conv", 64, 3, 1, 1), ("pool2", "pool", None, 2, 2, 0),
    ("conv3", "conv", 128, 3, 1, 1), ("pool3", "pool", None, 2, 2, 0),
    ("gap", "gap", None, None, None, None), ("fc", "fc", 10, None, None, None),
]
h = w = 64; c = 3; rf = 1; jump = 1; total = 0
print(f"{'layer':6} {'output shape':>16} {'params':>9} {'receptive field':>16}")
for name, kind, out, k, s, p in layers:
    if kind in ("conv", "pool"):
        params = (k * k * c + 1) * out if kind == "conv" else 0
        h = (h + 2 * p - k) // s + 1; w = (w + 2 * p - k) // s + 1
        rf += (k - 1) * jump; jump *= s
        c = out if kind == "conv" else c
    elif kind == "gap":
        params = 0; h = w = 1
    else:
        params = (c + 1) * out; c = out
    total += params
    print(f"{name:6} {str((c, h, w)):>16} {params:9,} {rf:13} px")
print(f"total parameters: {total:,}")
```

```text
layer      output shape    params  receptive field
conv1      (32, 64, 64)       896             3 px
pool1      (32, 32, 32)         0             4 px
conv2      (64, 32, 32)    18,496             8 px
pool2      (64, 16, 16)         0            10 px
conv3     (128, 16, 16)    73,856            18 px
pool3       (128, 8, 8)         0            22 px
gap         (128, 1, 1)         0            22 px
fc           (10, 1, 1)     1,290            22 px
total parameters: 94,538
```

Most parameters sit in the deeper convolutions; a fully connected layer on the flattened 128 × 8 × 8 map instead of global average pooling would add 81,930 parameters to the classifier alone. Production networks are bigger (ResNet-50 has about 25 million parameters, MobileNetV3-Small about 2.5 million) but follow the same arithmetic.

## A forward pass by hand

One convolution + ReLU + max pool on a digit, using an edge kernel instead of a learned one:

```python
import numpy as np
from sklearn.datasets import load_digits

img = load_digits().images[0] / 16.0            # a "0", 8x8, scaled to 0-1
k = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]]) / 4   # vertical-edge detector
conv = np.zeros((6, 6))
for y in range(6):
    for x in range(6):
        conv[y, x] = (img[y:y + 3, x:x + 3] * k).sum()   # 'valid' convolution: (8 - 3) / 1 + 1 = 6
relu = np.maximum(conv, 0)
pool = relu.reshape(3, 2, 3, 2).max(axis=(1, 3))          # 2x2 max pooling
np.set_printoptions(precision=2, suppress=True)
print("input (0 = background, 1 = ink):\n", img.round(1))
print("after ReLU (left edges of strokes):\n", relu)
print("after 2x2 max pool:\n", pool)
```

```text
input (0 = background, 1 = ink):
 [[0.  0.  0.3 0.8 0.6 0.1 0.  0. ]
 [0.  0.  0.8 0.9 0.6 0.9 0.3 0. ]
 [0.  0.2 0.9 0.1 0.  0.7 0.5 0. ]
 [0.  0.2 0.8 0.  0.  0.5 0.5 0. ]
 [0.  0.3 0.5 0.  0.  0.6 0.5 0. ]
 [0.  0.2 0.7 0.  0.1 0.8 0.4 0. ]
 [0.  0.1 0.9 0.3 0.6 0.8 0.  0. ]
 [0.  0.  0.4 0.8 0.6 0.  0.  0. ]]
after ReLU (left edges of strokes):
 [[0.72 0.66 0.   0.   0.   0.  ]
 [0.86 0.14 0.   0.41 0.3  0.  ]
 [0.73 0.   0.   0.53 0.5  0.  ]
 [0.61 0.   0.   0.59 0.47 0.  ]
 [0.69 0.   0.   0.62 0.16 0.  ]
 [0.7  0.23 0.   0.2  0.   0.  ]]
after 2x2 max pool:
 [[0.86 0.41 0.3 ]
 [0.73 0.59 0.5 ]
 [0.7  0.62 0.16]]
```

The feature map lights up where brightness increases from left to right: the left side of each stroke of the "0". A trained CNN learns dozens of such kernels per layer, then combines them.

## Training

1. Initialise weights randomly (or from a pretrained model, lesson 3.3).
2. For each mini-batch: forward pass → loss (**cross-entropy** for classification) → **backpropagation** computes gradients → an optimiser (SGD with momentum, AdamW) updates weights.
3. Repeat for many **epochs**, monitoring validation loss and accuracy; use **regularisation** (weight decay, augmentation, dropout) and a learning-rate schedule; stop when validation stops improving.

In PyTorch (shown for reference; this course's examples avoid a GPU dependency, so it is not run here):

```python
import torch, torch.nn as nn
model = nn.Sequential(
    nn.Conv2d(3, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(), nn.MaxPool2d(2),
    nn.Conv2d(32, 64, 3, padding=1), nn.BatchNorm2d(64), nn.ReLU(), nn.MaxPool2d(2),
    nn.Conv2d(64, 128, 3, padding=1), nn.BatchNorm2d(128), nn.ReLU(), nn.MaxPool2d(2),
    nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(128, 10))
opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
loss_fn = nn.CrossEntropyLoss()
for epoch in range(20):
    model.train()
    for x, y in train_loader:                      # batches of images and labels
        opt.zero_grad()
        loss = loss_fn(model(x), y)
        loss.backward()                            # backpropagation
        opt.step()
    # evaluate on the validation loader here and keep the best checkpoint
```

## Common mistakes

- **Wrong input normalisation** (different from what the model was trained with).
- **Learning rate too high** (loss explodes) or too low (nothing learns).
- **Overfitting small datasets** with big models trained from scratch.
- **Evaluating in training mode** (batch norm and dropout behave differently).
- **Channel order and layout** mix-ups (HWC versus CHW, RGB versus BGR).

## Try it

A 224 × 224 × 3 input passes through a convolution with 64 kernels of 7 × 7, stride 2, padding 3. What is the output shape and how many parameters does the layer have?

Possible answer: output size = floor((224 + 6 − 7) / 2) + 1 = 112, so 64 × 112 × 112; parameters = (7 × 7 × 3 + 1) × 64 = 148 × 64 = 9,472 (this is ResNet's first layer, which uses no bias because batch norm follows, giving 9,408).

## Summary

- CNNs stack convolutions (shared, learned kernels), activations, pooling, normalisation and residual connections, ending in pooling and a classifier.
- Output size is floor((W + 2P − K)/S) + 1; convolution parameters are (k·k·C_in + 1)·C_out; receptive fields grow with depth.
- Training minimises cross-entropy with backpropagation and an optimiser over mini-batches, monitored on validation data.

## Key terms

- **Convolutional layer:** A layer of learned kernels applied across the image.
- **Stride / padding:** Step size / border added around the input.
- **Pooling:** Downsampling by max or average over windows.
- **Receptive field:** The input region influencing a unit.
- **Residual connection:** Adding a layer's input to its output.
- **Cross-entropy:** The standard classification loss.
