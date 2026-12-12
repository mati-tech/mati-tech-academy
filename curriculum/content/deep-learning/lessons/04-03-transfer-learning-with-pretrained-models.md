---
title: Transfer learning with pretrained models
module: 4
position: 3
minutes: 35
objectives:
  - Explain why pretrained models work well on small datasets
  - Use a pretrained model as a feature extractor
  - Fine-tune a pretrained model with suitable learning rates
  - Find pretrained models in torchvision and Hugging Face
skills: [computer-vision-dl, pytorch-training]
sources:
  - title: "PyTorch tutorial: Transfer Learning for Computer Vision"
    url: https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html
  - title: "torchvision documentation: Models and pre-trained weights"
    url: https://docs.pytorch.org/vision/stable/models.html
  - title: "Hugging Face Hub: image classification models"
    url: https://huggingface.co/models?pipeline_tag=image-classification
---

## Why this matters

Most real projects don't have millions of labelled images; a clinic or a farm co-operative may have a few hundred. Training a CNN from scratch on that overfits badly. **Transfer learning** starts from a model already trained on a huge dataset (such as ImageNet, 1.2 million images in 1,000 classes) and adapts it. It is the default approach for practical computer vision, and it's cheap: often minutes on one GPU.

## Why it works

The early and middle layers of a network trained on ImageNet have learned general visual features: edges, textures, shapes and parts. Those are useful for almost any images. Only the last layers are specific to the original 1,000 classes, so we replace the final layer with one for our classes.

## Approach 1: feature extraction

Freeze the pretrained weights and train only a new head. Fast, and works with very little data.

```python
import torch
from torch import nn
from torchvision import models

weights = models.ResNet18_Weights.DEFAULT
model = models.resnet18(weights=weights)
preprocess = weights.transforms()          # the resizing and normalisation the model was trained with

for p in model.parameters():
    p.requires_grad = False                # freeze everything

num_classes = 4                            # for example: healthy, rust, blight, leaf spot
model.fc = nn.Linear(model.fc.in_features, num_classes)   # new head, trainable by default

optimizer = torch.optim.AdamW(model.fc.parameters(), lr=1e-3)
```

Use `preprocess` (or the same resize and normalisation values) for your images; the model expects inputs prepared the way it was trained. Add your own augmentation for training.

## Approach 2: fine-tuning

Unfreeze some or all layers and continue training with a **small** learning rate, so the general features adapt to your images without being destroyed. A common recipe:

1. Train only the head for a few epochs (approach 1).
2. Unfreeze the whole network (or the last blocks) and train with a lower rate, often 10× smaller for the backbone than for the head:

```python
for p in model.parameters():
    p.requires_grad = True

optimizer = torch.optim.AdamW([
    {"params": [p for n, p in model.named_parameters() if not n.startswith("fc.")], "lr": 1e-4},
    {"params": model.fc.parameters(), "lr": 1e-3},
], weight_decay=0.01)
```

Fine-tuning usually beats feature extraction when you have a few thousand images or your images look different from ImageNet photos (medical scans, satellite images, microscope slides).

## Which pretrained model?

| Model | Notes |
| --- | --- |
| ResNet-18/50 | Reliable, widely used baselines |
| EfficientNet, ConvNeXt | Better accuracy for their size |
| MobileNetV3 | Small and fast, good for phones and edge devices |
| Vision transformers (ViT), DINOv2, CLIP | Strong general features; CLIP also links images and text |

torchvision provides many with `weights=...`; the Hugging Face Hub and the `timm` library have thousands more. Check each model's **licence** and what data it was trained on before using it in a product.

## How much data do you need?

As a rough guide: with transfer learning, a few dozen to a few hundred images per class can give useful results for distinct classes; similar-looking classes need more. Keep a clean validation and test set, preferably from different days, places or devices than the training images, so you measure how the model handles new conditions.

## Common mistakes

- **Not using the pretrained model's preprocessing** (wrong image size or normalisation).
- **Fine-tuning everything with a large learning rate** from the start, wiping out the pretrained features.
- **Forgetting `model.eval()`** with batch-norm models during evaluation.
- **Images from the same patient, field or session in both training and test sets**, inflating results.

## Try it

1. You have 300 photos of 3 types of cassava leaf disease. Outline your approach in four steps.
2. After unfreezing the whole ResNet with lr=1e-2, validation accuracy drops from 85% to 40%. What happened?

Possible answers: 1. Split by field/date into train/validation/test; load a pretrained model (for example ResNet-50 or EfficientNet) with its preprocessing and add augmentation; train a new 3-class head with the backbone frozen; then fine-tune the whole model with a small rate (about 1e-4) and early stopping, and evaluate once on the test set with a confusion matrix. 2. The learning rate was too high for fine-tuning: big updates destroyed the pretrained features. Use about 1e-4 (or 1e-5) for the backbone.

## Summary

- Transfer learning reuses features learned on large datasets; it's the default for small datasets.
- Feature extraction: freeze the backbone, train a new head. Fine-tuning: then unfreeze with a small learning rate.
- Use the model's own preprocessing, check licences, and split data so the test set represents new conditions.

## Key terms

- **Transfer learning:** Reusing a model trained on one task as the start for another.
- **Backbone:** The pretrained feature-extracting part of a model.
- **Head:** The final task-specific layers.
- **Freezing:** Setting `requires_grad = False` so weights don't change.
- **Fine-tuning:** Continuing to train pretrained weights on new data.
