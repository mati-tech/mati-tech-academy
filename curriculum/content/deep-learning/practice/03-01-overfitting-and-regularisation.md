---
title: Fight overfitting
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

Start from your Fashion-MNIST model (or any model that overfits) and deliberately make it overfit, then fix it.

1. Train on only 2,000 training images with a large network (for example 1,024 → 1,024 hidden units) for 50 epochs. Plot training and validation loss and point out where overfitting starts.
2. Try each change separately, keeping everything else fixed: weight decay (AdamW, 0.01 and 0.1), dropout (0.3 and 0.5), early stopping, and a simple augmentation (random crop with padding 2 or small shifts).
3. Combine the two best changes.
4. Report the best validation accuracy and the epoch it was reached for each run in a table.

## What to hand in

A link to your notebook and a text answer with the plots from step 1, the results table and a short paragraph on which techniques helped most and why.

## How it's graded

| Criterion | Points |
| --- | --- |
| Overfitting reproduced and identified on the curves | 5 |
| Each technique tested fairly, one change at a time | 7 |
| Combination tried | 3 |
| Clear table and sound explanation | 5 |
