---
title: Fine-tune an image classifier
kind: homework
submit: [link, text]
points: 15
minutes: 240
---

## Task

Collect or choose a small dataset (3–5 classes, 50–200 images per class, for example types of leaves, recyclable materials or tools), split by source (photo session or location) into train, validation and test.

1. Train a baseline: a classical classifier on simple features (colour histograms, HOG) or embeddings.
2. Fine-tune a pretrained CNN (for example ResNet-18 or MobileNetV3 in PyTorch; a free GPU notebook is fine): first the head only, then more layers.
3. Compare with and without augmentation, choosing augmentations that match real variation.
4. Report accuracy, per-class precision and recall and the confusion matrix on the test set; show misclassified examples.
5. Check for leakage (duplicates across splits) and describe what you found.

## What to hand in

A link to your notebook or code, and a text answer with results, error analysis and leakage check.

## How it's graded

| Criterion | Points |
| --- | --- |
| Sound data collection and splits | 3 |
| Baseline and fine-tuned models | 5 |
| Augmentation experiment | 3 |
| Evaluation and error analysis | 4 |
