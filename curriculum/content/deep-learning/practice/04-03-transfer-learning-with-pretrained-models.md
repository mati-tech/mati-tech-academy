---
title: Transfer learning on your own images
kind: homework
submit: [link, text]
points: 25
minutes: 180
---

## Task

Build an image classifier for 3–5 classes from a small dataset you collect or choose (for example local foods, plant leaves, vehicles, or a public dataset such as Oxford Flowers or a Kaggle crop-disease set; at least 40 images per class).

1. Split into train/validation/test so that near-duplicate photos (same object, same session) don't appear in different splits. Explain how you did it.
2. Train a small CNN from scratch as a baseline.
3. Use a pretrained model (for example ResNet-18 or MobileNetV3) with its preprocessing: first train only a new head with the backbone frozen.
4. Fine-tune the whole model with a smaller learning rate for the backbone.
5. Report validation accuracy for 2, 3 and 4, then test accuracy once for the best one, with a confusion matrix.
6. Show three misclassified test images and explain each mistake.

## What to hand in

A link to your notebook (and dataset or its source) and a text answer with your split method, the results table, the confusion matrix and the error analysis.

## How it's graded

| Criterion | Points |
| --- | --- |
| Leak-free split, explained | 5 |
| Baseline from scratch | 3 |
| Feature extraction with correct preprocessing | 5 |
| Fine-tuning with suitable learning rates | 5 |
| Test evaluation and confusion matrix | 4 |
| Thoughtful error analysis | 3 |
