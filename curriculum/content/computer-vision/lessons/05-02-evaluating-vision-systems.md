---
title: Evaluating vision systems
module: 5
position: 2
minutes: 40
objectives:
  - Compute precision, recall and average precision
  - Build representative test sets
  - Analyse errors by slice
skills: [visual-recognition-models, vision-systems-deployment]
sources:
  - title: "COCO detection evaluation"
    url: https://cocodataset.org/#detection-eval
  - title: "Padilla et al. (2020): A survey on performance metrics for object-detection algorithms"
    url: https://ieeexplore.ieee.org/document/9145130
  - title: "Google: Rules of machine learning"
    url: https://developers.google.com/machine-learning/guides/rules-of-ml
---

## Why this matters

A vision model that scores 0.9 on a benchmark can still fail in the field: at night, on a different camera, on dark-skinned faces, on rare but critical defects. Honest evaluation answers the questions stakeholders really ask: how often will it miss what matters, how often will it raise false alarms, and where does it fail? Getting this right is often more valuable than a better architecture.

## Precision, recall and thresholds

For detection, a prediction is a **true positive** if it matches an unmatched ground-truth object of the same class with IoU ≥ threshold; otherwise a **false positive**; unmatched ground truth are **false negatives**.

- **Precision** = TP / (TP + FP): how many alarms are real.
- **Recall** = TP / (TP + FN): how many real objects are found.

Every confidence threshold gives a (precision, recall) pair; the **precision–recall curve** shows the trade-off. **Average precision (AP)** summarises it as the area under the (interpolated) curve; **mAP** averages AP over classes. COCO's main metric averages over IoU thresholds from 0.5 to 0.95, rewarding precise boxes; "AP50" uses IoU 0.5 only.

```python
import numpy as np

# predictions for one class across a test set: (confidence, is_true_positive at IoU >= 0.5)
preds = [(0.97, 1), (0.95, 1), (0.93, 1), (0.91, 0), (0.88, 1), (0.85, 1), (0.81, 1), (0.77, 0),
         (0.72, 1), (0.66, 1), (0.61, 0), (0.55, 1), (0.48, 0), (0.42, 1), (0.37, 0), (0.30, 0),
         (0.26, 1), (0.21, 0), (0.15, 0), (0.10, 0)]
n_gt = 14                                                   # objects in the ground truth
preds.sort(key=lambda p: -p[0])
tp = np.cumsum([p[1] for p in preds]); fp = np.cumsum([1 - p[1] for p in preds])
precision = tp / (tp + fp); recall = tp / n_gt

# COCO-style 101-point interpolated AP
interp = np.maximum.accumulate(precision[::-1])[::-1]
ap = np.mean([interp[recall >= r].max() if (recall >= r).any() else 0 for r in np.linspace(0, 1, 101)])
print(f"AP50 = {ap:.3f}")
for thr in (0.9, 0.7, 0.5, 0.3):
    k = sum(p[0] >= thr for p in preds)
    print(f"threshold {thr}: precision {precision[k - 1]:.2f}, recall {recall[k - 1]:.2f}  ({int(tp[k - 1])} found, {int(fp[k - 1])} false alarms)")
print(f"maximum recall reachable: {recall[-1]:.2f} (some objects are never detected)")
```

```text
AP50 = 0.661
threshold 0.9: precision 0.75, recall 0.21  (3 found, 1 false alarms)
threshold 0.7: precision 0.78, recall 0.50  (7 found, 2 false alarms)
threshold 0.5: precision 0.75, recall 0.64  (9 found, 3 false alarms)
threshold 0.3: precision 0.62, recall 0.71  (10 found, 6 false alarms)
maximum recall reachable: 0.79 (some objects are never detected)
```

The deployment threshold is a business decision: a safety system that must not miss people chooses high recall and accepts false alarms (with a human check); an automatic sorter that throws away product chooses high precision.

## Representative test sets

- **Match deployment**: same cameras, positions, lighting, seasons, populations, image quality, class balance (or weight results to it).
- **Independent**: different times, sites or subjects from training data (lesson 3.3).
- **Large enough for the rare cases** you care about: with 20 examples of a critical defect, a measured recall of 90% has a wide confidence interval (roughly 70–97%).
- **Labelled carefully**: double-annotate a sample to measure label quality; models can't be evaluated more accurately than the labels.
- **Frozen**: versioned, not used for tuning; add a new slice rather than editing it silently.

## Slice analysis

Overall metrics hide failures. Break results down by conditions:

```python
import numpy as np
rng = np.random.default_rng(7)
slices = {  # slice: (number of objects, true recall of the model in that slice)
    "daylight": (900, 0.94), "dusk": (180, 0.86), "night": (120, 0.62),
    "rain": (80, 0.71), "small objects (<32 px)": (150, 0.55), "camera B (new site)": (100, 0.78),
}
total_found = total = 0
for name, (n, r) in slices.items():
    found = rng.binomial(n, r)
    total_found += found; total += n
    lo, hi = [(found + z * z / 2 + s * z * np.sqrt(found * (n - found) / n + z * z / 4)) / (n + z * z) for z, s in ((1.96, -1), (1.96, 1))]
    print(f"{name:24} n={n:4}  recall {found / n:.2f}  (95% CI {lo:.2f}-{hi:.2f})")
print(f"{'overall':24} n={total:4}  recall {total_found / total:.2f}")
```

```text
daylight                 n= 900  recall 0.93  (95% CI 0.91-0.95)
dusk                     n= 180  recall 0.87  (95% CI 0.82-0.91)
night                    n= 120  recall 0.68  (95% CI 0.60-0.76)
rain                     n=  80  recall 0.74  (95% CI 0.63-0.82)
small objects (<32 px)   n= 150  recall 0.55  (95% CI 0.47-0.62)
camera B (new site)      n= 100  recall 0.78  (95% CI 0.69-0.85)
overall                  n=1530  recall 0.85
```

Overall recall looks fine because daylight dominates the test set, while night, rain and small objects are much worse. That tells you where to collect data, whether to add infrared lighting, or where the system shouldn't be trusted without a human.

## Beyond accuracy

Measure **latency** and **throughput** on target hardware, **robustness** to blur, noise and compression, **calibration** of confidence scores (does 0.9 mean right 90% of the time?), and **fairness** across demographic groups where people are involved (lesson 6.2).

## Common mistakes

- **Reporting only mAP** without the operating threshold's precision and recall.
- **Test sets unlike production.**
- **Small slices** reported without confidence intervals.
- **Comparing models with different IoU thresholds** or evaluation code.
- **Ignoring label errors.**

## Try it

A defect detector has precision 0.95 and recall 0.80 at the chosen threshold. Defects occur in 1% of 10,000 parts per day. How many defects are missed and how many good parts are flagged per day?

Possible answer: 100 defective parts per day; recall 0.80 finds 80 and misses 20. Precision 0.95 means flagged parts are 95% defective: 80 / 0.95 ≈ 84 flagged, so about 4 good parts flagged. Whether 20 missed defects a day is acceptable depends on their cost; you might lower the threshold to raise recall and accept more false alarms for a human to check.

## Summary

- Precision, recall and the PR curve describe detector trade-offs; AP and mAP summarise them, with IoU thresholds defining matches.
- Test sets must be representative, independent, large enough for rare cases, well labelled and frozen.
- Analyse by slice with confidence intervals, and measure latency, robustness, calibration and fairness too.

## Key terms

- **Precision / recall:** Share of predictions that are right / share of objects found.
- **Average precision (AP):** Area under the precision–recall curve.
- **mAP:** AP averaged over classes (and sometimes IoU thresholds).
- **Operating threshold:** The confidence cut-off used in deployment.
- **Slice analysis:** Evaluating performance on subsets of data.
- **Confidence calibration:** How well scores match actual correctness rates.
