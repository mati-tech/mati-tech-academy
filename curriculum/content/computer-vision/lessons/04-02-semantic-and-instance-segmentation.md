---
title: Semantic and instance segmentation
module: 4
position: 2
minutes: 35
objectives:
  - Distinguish semantic, instance and panoptic segmentation
  - Measure masks with IoU and Dice
  - Choose segmentation models
skills: [visual-recognition-models]
sources:
  - title: "Ronneberger et al. (2015): U-Net"
    url: https://arxiv.org/abs/1505.04597
  - title: "He et al. (2017): Mask R-CNN"
    url: https://arxiv.org/abs/1703.06870
  - title: "Kirillov et al. (2023): Segment Anything"
    url: https://arxiv.org/abs/2304.02643
---

## Why this matters

Boxes are too coarse for many tasks: a radiologist needs the exact outline of a tumour to measure its volume; a farm robot needs the shape of a weed to spray it and not the crop; a photo editor needs to cut out a person; a self-driving car needs to know which pixels are drivable road. **Segmentation** labels pixels, giving precise shapes and areas.

## Three kinds

| Kind | Output | Example |
|---|---|---|
| **Semantic** | A class per pixel (road, car, sky), no distinction between objects of the same class | Drivable area, land-cover maps |
| **Instance** | A mask per object, with class | Each cell, each person, each fruit |
| **Panoptic** | Both: every pixel has a class, and countable objects ("things") have instance IDs | Full scene understanding |

## Models

- **U-Net** and its variants: encoder–decoder with skip connections; the standard in medical imaging, works well with little data.
- **DeepLabv3+**: atrous (dilated) convolutions for context.
- **Mask R-CNN**: a detector that also predicts a mask per box (instance segmentation).
- **Mask2Former / OneFormer**: transformer-based, handle semantic, instance and panoptic tasks.
- **Segment Anything (SAM, SAM 2)**: promptable segmentation (click a point or draw a box and get a mask), excellent for speeding up annotation and for zero-shot use; doesn't know your class names by itself.

## Measuring masks

**IoU** (Jaccard) = |A ∩ B| / |A ∪ B|; **Dice** = 2|A ∩ B| / (|A| + |B|), common in medical imaging. Dice is always at least as large as IoU (Dice = 2·IoU / (1 + IoU)). For semantic segmentation, report **mean IoU** over classes; for medical work, also boundary metrics such as the Hausdorff distance, because a small IoU change can hide a large boundary error.

```python
import numpy as np

def disk(h, w, cy, cx, r):
    yy, xx = np.ogrid[:h, :w]
    return (yy - cy) ** 2 + (xx - cx) ** 2 <= r ** 2

def scores(gt, pred):
    inter = (gt & pred).sum(); union = (gt | pred).sum()
    return inter / union, 2 * inter / (gt.sum() + pred.sum())

H = W = 200
gt = disk(H, W, 100, 100, 40)                              # true lesion
cases = {
    "shifted by 5 px": disk(H, W, 105, 100, 40),
    "radius 10% too big": disk(H, W, 100, 100, 44),
    "radius 25% too small": disk(H, W, 100, 100, 30),
    "correct + false blob": disk(H, W, 100, 100, 40) | disk(H, W, 30, 160, 12),
}
for name, pred in cases.items():
    i, d = scores(gt, pred)
    area_err = pred.sum() / gt.sum() - 1
    print(f"{name:22} IoU {i:.3f}  Dice {d:.3f}  area error {area_err:+.0%}")

small_gt = disk(H, W, 50, 50, 6)
small_pred = disk(H, W, 52, 50, 6)                         # 2 px shift of a small object
i, d = scores(small_gt, small_pred)
print(f"{'small object, 2 px shift':22} IoU {i:.3f}  Dice {d:.3f}")
```

```text
shifted by 5 px        IoU 0.854  Dice 0.921  area error +0%
radius 10% too big     IoU 0.827  Dice 0.905  area error +21%
radius 25% too small   IoU 0.561  Dice 0.719  area error -44%
correct + false blob   IoU 0.919  Dice 0.958  area error +9%
small object, 2 px shift IoU 0.650  Dice 0.788
```

Notice how harshly the same pixel error is punished for small objects, and that a false blob elsewhere costs IoU even though the main mask is perfect. Report metrics by object size and look at errors visually.

## Practical tips

- **Annotation is expensive**: use SAM-assisted tools, label a few hundred well-chosen images, and check agreement between annotators (often the ceiling for achievable IoU).
- **Class imbalance** (a lesion is 1% of pixels): use Dice or focal loss and evaluate per class.
- **High-resolution images** (satellite, pathology slides): tile with overlap and stitch predictions.
- **Post-processing**: remove tiny components, fill holes, enforce known shapes (lesson 2.2).

## Common mistakes

- **Reporting pixel accuracy** when background dominates.
- **Averaging IoU over images** in a way that hides empty-mask cases (decide how to score images with no object).
- **Inconsistent boundaries** between annotators.
- **Resizing masks with smooth interpolation.**
- **Using SAM output as ground truth** without review.

## Try it

A model segments road pixels with 97% pixel accuracy, but the road is 20% of pixels and the IoU for road is 0.82. Which number would you report to the self-driving team and why?

Possible answer: report the road IoU (0.82) along with per-class IoU and mean IoU, and errors near the vehicle and at boundaries; pixel accuracy is dominated by the many easy non-road pixels and hides errors on the class that matters. Also report performance by condition (night, rain) and distance.

## Summary

- Semantic segmentation labels pixels by class; instance segmentation gives each object a mask; panoptic does both.
- U-Net, DeepLab, Mask R-CNN, Mask2Former and promptable SAM cover different needs.
- Measure with IoU and Dice (plus boundary metrics), by class and object size; small objects and false blobs are punished hard.

## Key terms

- **Semantic segmentation:** Per-pixel class labels.
- **Instance segmentation:** Separate masks for each object.
- **Panoptic segmentation:** Combining semantic and instance segmentation.
- **Dice coefficient:** 2|A∩B| / (|A| + |B|).
- **Mean IoU:** IoU averaged over classes.
- **Promptable segmentation:** Producing masks from clicks, boxes or text prompts.
