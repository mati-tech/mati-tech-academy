---
title: Transfer learning and data augmentation
module: 3
position: 3
minutes: 40
objectives:
  - Fine-tune a pretrained network
  - Augment images without changing labels
  - Avoid leakage between splits
skills: [visual-recognition-models]
sources:
  - title: "PyTorch: Transfer learning for computer vision tutorial"
    url: https://pytorch.org/tutorials/beginner/transfer_learning_tutorial.html
  - title: "torchvision: Transforming and augmenting images"
    url: https://pytorch.org/vision/stable/transforms.html
  - title: "Kornblith et al. (2019): Do better ImageNet models transfer better?"
    url: https://arxiv.org/abs/1805.08974
---

## Why this matters

Few teams have millions of labelled images. A clinic may have 2,000 labelled scans, a factory 500 photos of defects. Training a CNN from scratch on that overfits badly. **Transfer learning** starts from a network pretrained on a large dataset (ImageNet, or larger web-scale datasets), whose early layers already detect edges, textures and shapes, and adapts it to the new task. **Data augmentation** multiplies the effective size of the dataset. Together they make useful models possible with hundreds of examples. Done carelessly, they also make it easy to fool yourself with **leakage**.

## Transfer learning strategies

| Strategy | When | How |
|---|---|---|
| **Feature extraction** | Very small data, similar domain | Freeze the backbone, train only a new classifier head |
| **Fine-tuning** | Moderate data | Train the head first, then unfreeze some or all layers with a small learning rate |
| **Full training** | Large data, very different domain | Start from pretrained weights anyway (usually still helps) |

Choose a backbone by accuracy, speed and size (ResNet-50, EfficientNet, ConvNeXt, MobileNetV3 for edge devices, vision transformers such as ViT or DINOv2 features). Use the **same preprocessing** (resize, normalisation mean and std) as in pretraining.

```python
# reference code (needs PyTorch and torchvision; not run here)
import torch, torch.nn as nn
from torchvision import models, transforms
weights = models.ResNet50_Weights.IMAGENET1K_V2
model = models.resnet50(weights=weights)
for p in model.parameters():
    p.requires_grad = False                     # stage 1: freeze the backbone
model.fc = nn.Linear(model.fc.in_features, 3)   # new head for 3 classes (e.g. ok, scratch, dent)
train_tf = transforms.Compose([
    transforms.RandomResizedCrop(224, scale=(0.7, 1.0)),
    transforms.RandomHorizontalFlip(),
    transforms.ColorJitter(0.2, 0.2, 0.2),
    transforms.ToTensor(),
    transforms.Normalize(weights.transforms().mean, weights.transforms().std)])
# stage 2: unfreeze layer4 and fine-tune with a learning rate about 10x smaller
```

## Augmentation

Random changes that keep the label valid: flips (not for text or where left/right matters), small rotations and crops, scale, brightness, contrast, colour jitter, blur, noise, cutout, mixup and CutMix. Choose augmentations that match **real variation** in deployment: a fixed overhead camera doesn't need big rotations; phone photos do. For detection and segmentation, transform the boxes and masks with the image (libraries like Albumentations do this).

A small experiment: train on clean digits, test on digits shifted by one or two pixels (like a camera that isn't perfectly aligned), with and without shift augmentation:

```python
import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.svm import SVC

d = load_digits()
Xtr, Xte, ytr, yte = train_test_split(d.images, d.target, test_size=0.3, random_state=0, stratify=d.target)
rng = np.random.default_rng(0)

def shift(img, dy, dx):
    out = np.zeros_like(img)
    ys, yd = (slice(0, 8 - dy), slice(dy, 8)) if dy >= 0 else (slice(-dy, 8), slice(0, 8 + dy))
    xs, xd = (slice(0, 8 - dx), slice(dx, 8)) if dx >= 0 else (slice(-dx, 8), slice(0, 8 + dx))
    out[yd, xd] = img[ys, xs]
    return out

shifted_test = np.array([shift(im, *rng.integers(-2, 3, 2)) for im in Xte])
aug_X = [Xtr] + [np.array([shift(im, *rng.integers(-2, 3, 2)) for im in Xtr]) for _ in range(4)]
aug_X = np.concatenate(aug_X); aug_y = np.tile(ytr, 5)

flat = lambda a: a.reshape(len(a), -1)
for name, (X, y) in {"no augmentation": (Xtr, ytr), "with shift augmentation": (aug_X, aug_y)}.items():
    m = SVC(gamma="scale").fit(flat(X), y)
    print(f"{name:24} train size {len(X):5}  clean test {m.score(flat(Xte), yte):.3f}  shifted test {m.score(flat(shifted_test), yte):.3f}")
```

```text
no augmentation          train size  1257  clean test 0.987  shifted test 0.196
with shift augmentation  train size  6285  clean test 0.991  shifted test 0.928
```

The model trained only on centred digits collapses when inputs shift; augmentation recovers most of the accuracy while keeping clean performance. CNNs are more tolerant of shifts than an SVM on raw pixels, but the lesson holds: if deployment varies in a way training data doesn't, augment for it (or collect such data).

## Leakage

Leakage makes test results look better than reality:

- **Near-duplicates** across splits (burst photos, video frames, the same product photographed twice).
- **Same subject** in train and test (same patient, same machine, same field).
- **Augmenting before splitting** (augmented copies of a test image end up in training).
- **Shortcuts**: the label correlates with something irrelevant (a hospital's scanner model, a ruler next to malignant lesions, a watermark), so the model learns the shortcut.

Split by group (patient, batch, video), deduplicate with perceptual hashes, augment only the training set, and test on data from a new site or time period.

## Common mistakes

- **Training from scratch** on a few hundred images.
- **Large learning rates** that destroy pretrained features.
- **Augmentations that change the label** (flipping "b" into "d", rotating a "6" into a "9").
- **Mismatched normalisation** between pretraining and fine-tuning.
- **Leakage** through duplicates, groups or augmentation order.

## Try it

A team reports 99% accuracy detecting pneumonia from chest X-rays from two hospitals; pneumonia cases mostly came from hospital A. What might be wrong and how would you check?

Possible answer: the model may have learned hospital-specific cues (scanner, text markers, image processing) rather than pneumonia: a shortcut. Check performance within each hospital separately, test on a third hospital, use saliency maps to see where the model looks, balance cases across hospitals, split by patient, and remove burned-in text.

## Summary

- Transfer learning adapts pretrained backbones (feature extraction, then fine-tuning with small learning rates) with matching preprocessing.
- Augmentation should mirror real deployment variation and keep labels valid; it greatly improves robustness, as the shifted-digit test shows.
- Prevent leakage with group splits, deduplication, augmenting only training data and testing on new sites; watch for shortcuts.

## Key terms

- **Transfer learning:** Reusing a model trained on one task for another.
- **Backbone:** The feature-extracting part of a network.
- **Fine-tuning:** Continuing training of pretrained weights on new data.
- **Data augmentation:** Random label-preserving transformations of training data.
- **Leakage:** Information from test data influencing training or evaluation.
- **Shortcut learning:** A model relying on spurious cues.
