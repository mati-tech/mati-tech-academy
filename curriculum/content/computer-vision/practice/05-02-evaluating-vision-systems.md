---
title: Evaluate a detector honestly
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

Take a pretrained object detector (for example a small YOLO or RT-DETR model) and a set of at least 100 images you annotate yourself for one or two classes (people, cars, bottles), covering several conditions (lighting, distance, crowding).

1. Write your own evaluation code: match predictions to ground truth by IoU, compute the precision–recall curve, AP50 and AP over IoU 0.5–0.95; compare with a library (for example `pycocotools` or `torchmetrics`) to check it.
2. Report precision and recall at three thresholds and recommend one for a stated use case.
3. Slice the results by condition with confidence intervals.
4. Analyse 20 errors: categories (missed small objects, duplicates, localisation, label errors).

## What to hand in

A link to your code and annotations, and a text answer with metrics, slices, threshold recommendation and error analysis.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct metric implementation, checked | 5 |
| Threshold recommendation tied to the use case | 3 |
| Slice analysis with uncertainty | 4 |
| Error analysis | 3 |
