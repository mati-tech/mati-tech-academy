---
title: Convolutional neural networks
module: 4
position: 1
minutes: 35
objectives:
  - Explain why fully connected networks are a poor fit for images
  - Describe convolution, filters, stride, padding and pooling
  - Calculate output shapes and parameter counts of conv layers
  - Build a small CNN in PyTorch
skills: [computer-vision-dl]
sources:
  - title: "Stanford CS231n: Convolutional Neural Networks"
    url: https://cs231n.github.io/convolutional-networks/
  - title: "PyTorch documentation: Conv2d"
    url: https://docs.pytorch.org/docs/stable/generated/torch.nn.Conv2d.html
  - title: "Dive into Deep Learning: Convolutional Neural Networks"
    url: https://d2l.ai/chapter_convolutional-neural-networks/index.html
---

## Why this matters

Images are the classic deep-learning success: medical scans, quality inspection in factories, reading number plates, sorting crops. Convolutional neural networks (CNNs) are the architecture that made this work, and their ideas (local patterns, shared weights) still appear in modern vision models.

## Why not a fully connected network?

A 224×224 colour image has 224 × 224 × 3 = 150,528 numbers. A single fully connected layer with 1,000 neurons would need 150 million weights, would overfit, and would have to learn "an edge" separately at every position. Images have structure we can exploit:

- **Locality:** nearby pixels belong together (edges, textures).
- **Translation:** a cat is a cat whether it's top-left or bottom-right.

## Convolution

A **filter** (kernel) is a small grid of weights, for example 3×3, that slides across the image. At each position it multiplies the pixels under it by its weights and adds them up, giving one number in the output **feature map**. The same filter is used everywhere (**weight sharing**), so it finds its pattern at any position.

Here is a vertical-edge filter applied to a tiny image that is dark on the left and bright on the right:

```python
import numpy as np

image = np.array([[0, 0, 0, 9, 9, 9]] * 5, dtype=float)   # 5x6: dark left, bright right
kernel = np.array([[-1, 0, 1],
                   [-1, 0, 1],
                   [-1, 0, 1]], dtype=float)                # responds to left-to-right brightening

def conv2d(img, k):
    kh, kw = k.shape
    out = np.zeros((img.shape[0] - kh + 1, img.shape[1] - kw + 1))
    for i in range(out.shape[0]):
        for j in range(out.shape[1]):
            out[i, j] = np.sum(img[i:i+kh, j:j+kw] * k)
    return out

print(conv2d(image, kernel))
```

```text
[[ 0. 27. 27.  0.]
 [ 0. 27. 27.  0.]
 [ 0. 27. 27.  0.]]
```

The output is large exactly where the edge is and zero in flat regions. In a CNN, nobody designs these filters: the network **learns** the weights of dozens or hundreds of filters by backpropagation. Early layers typically learn edges and colours, middle layers textures and parts, and deep layers whole objects.

(Strictly, deep-learning libraries compute cross-correlation, which doesn't flip the kernel; since the weights are learned, the difference doesn't matter.)

## Channels, stride and padding

- **Channels:** a colour image has 3 input channels. Each filter spans all input channels (a 3×3 filter on RGB has 3×3×3 weights plus a bias). A layer with 32 filters produces 32 output channels.
- **Padding:** adding a border of zeros so the output keeps the input's size (`padding=1` for a 3×3 kernel).
- **Stride:** how far the filter moves each step. Stride 2 halves the width and height.

Output size per dimension: **(input + 2 × padding − kernel) / stride + 1** (rounded down).

```python
import torch
from torch import nn

conv = nn.Conv2d(in_channels=3, out_channels=32, kernel_size=3, padding=1)
x = torch.randn(8, 3, 64, 64)              # batch of 8 RGB 64x64 images: (N, C, H, W)
print(conv(x).shape)                       # torch.Size([8, 32, 64, 64])
print(sum(p.numel() for p in conv.parameters()))   # 32*3*3*3 + 32 = 896
```

896 parameters, compared with millions for a fully connected layer of similar output size.

## Pooling

**Max pooling** (`nn.MaxPool2d(2)`) takes the largest value in each 2×2 window, halving width and height. It reduces computation and makes the network a little tolerant of small shifts. Many modern networks use stride-2 convolutions instead. At the end, **global average pooling** (`nn.AdaptiveAvgPool2d(1)`) averages each channel to one number before the final classifier.

## A small CNN

```python
class SmallCNN(nn.Module):
    def __init__(self, num_classes=10):
        super().__init__()
        def block(cin, cout):
            return nn.Sequential(
                nn.Conv2d(cin, cout, 3, padding=1), nn.BatchNorm2d(cout), nn.ReLU(),
                nn.Conv2d(cout, cout, 3, padding=1), nn.BatchNorm2d(cout), nn.ReLU(),
                nn.MaxPool2d(2))
        self.features = nn.Sequential(block(3, 32), block(32, 64), block(64, 128))
        self.head = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Dropout(0.3),
                                  nn.Linear(128, num_classes))

    def forward(self, x):
        return self.head(self.features(x))
```

The pattern is typical: channels grow (32 → 64 → 128) while spatial size shrinks (32 → 16 → 8 → 4 for a 32×32 input). Famous architectures follow the same idea with more depth and tricks: VGG, ResNet (residual connections), EfficientNet and ConvNeXt. Vision transformers (ViT) split images into patches and use attention instead (lesson 5.2).

## Common mistakes

- **Wrong tensor layout:** PyTorch expects (batch, channels, height, width); image libraries often give (height, width, channels).
- **Miscalculating the size before the first `nn.Linear`.** Global average pooling avoids this.
- **Forgetting to normalise pixel values.**
- **Using a CNN from scratch on a small dataset** when transfer learning (lesson 4.3) would do far better.

## Try it

1. A 32×32×3 input goes through `nn.Conv2d(3, 16, kernel_size=5)` (no padding, stride 1). What is the output shape and how many parameters does the layer have?
2. What does `nn.Conv2d(16, 16, 3, stride=2, padding=1)` do to a 28×28 feature map?

Possible answers: 1. (32 − 5)/1 + 1 = 28, so 16×28×28. Parameters: 16 × (5 × 5 × 3) + 16 = 1,216. 2. (28 + 2 − 3)/2 + 1 = 14 (rounded down from 14.5), so 14×14 with 16 channels.

## Summary

- CNNs exploit locality and translation: small learned filters slide over the image with shared weights.
- Output size = (input + 2·padding − kernel)/stride + 1; parameters = out × (k × k × in) + out.
- Pooling or stride-2 convolutions shrink the spatial size while channels grow.
- Global average pooling and a linear layer make the classifier head.

## Key terms

- **Filter (kernel):** A small grid of learned weights that detects a pattern.
- **Feature map:** The output of one filter across the image.
- **Weight sharing:** Using the same filter weights at every position.
- **Padding / stride:** Border added to the input / step size of the filter.
- **Pooling:** Downsampling by taking the max or average in small windows.
