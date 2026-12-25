---
title: "Case study: visual inspection on a production line"
module: 6
position: 1
minutes: 45
objectives:
  - Design an inspection system end to end
  - Combine classical and learned methods
  - Set thresholds from business costs
skills: [image-processing, visual-recognition-models, vision-systems-deployment]
sources:
  - title: "MVTec AD: anomaly detection dataset and paper"
    url: https://www.mvtec.com/company/research/datasets/mvtec-ad
  - title: "Roth et al. (2022): Towards total recall in industrial anomaly detection (PatchCore)"
    url: https://arxiv.org/abs/2106.08265
  - title: "Anomalib library"
    url: https://github.com/open-edge-platform/anomalib
---

## Why this matters

Automated visual inspection is one of the most widespread industrial uses of computer vision: checking welds, labels, PCBs, tablets, castings, textiles, bottle caps. It combines everything in this course: optics and lighting, classical image processing, learned models, evaluation with business costs, fast deployment and monitoring. It also shows a recurring truth: the camera, lighting and process often matter more than the model.

## The brief

A plant makes 60 mm aluminium discs, 2 per second. Defects: scratches longer than 3 mm, dents, and missing centre holes. Today two people inspect by eye and miss an estimated 10% of defects. A shipped defect costs 4,000 RUB (complaint, replacement, shipping); scrapping a good part costs 150 RUB. Defect rate is about 2%.

## Design

1. **Imaging**: a fixed camera above the belt, triggered by a sensor; diffuse dome lighting to suppress reflections, plus a low-angle light to make scratches visible. Resolution: a 3 mm scratch should span at least 10 pixels → 0.3 mm/px or better → about 250 px across the disc; choose 0.1 mm/px for margin (a 600 × 600 crop).
2. **Classical stage**: locate the disc (Hough circle or threshold + contour), check the centre hole by measuring the inner circle (simple, exact, explainable), normalise rotation and position.
3. **Learned stage**: defects are rare and varied, so start with **anomaly detection** trained only on good parts (PatchCore, PaDiM from the Anomalib library); it outputs an anomaly score and a heat map. Later, once enough defects are collected, add a supervised classifier or detector for defect types.
4. **Decision**: threshold the anomaly score (below), plus hard rules (missing hole = reject).
5. **Human loop**: borderline scores go to an operator screen with the heat map; their decisions are logged for retraining.
6. **Deployment**: ONNX/OpenVINO on an industrial PC, under 100 ms per part including capture; monitoring of image brightness, focus and score distributions.

## Choosing the threshold from costs

With anomaly scores for a validation set of good and defective parts, choose the threshold that minimises expected cost per part:

```python
import numpy as np

rng = np.random.default_rng(42)
good = rng.normal(0.30, 0.08, 5000)             # anomaly scores of good parts (validation)
bad = rng.normal(0.62, 0.12, 250)               # scores of known defective parts
defect_rate, cost_miss, cost_scrap = 0.02, 4000, 150

best = None
print(f"{'threshold':>9} {'recall':>7} {'false reject':>13} {'cost per 1,000 parts':>21}")
for t in np.arange(0.35, 0.66, 0.05):
    recall = (bad >= t).mean(); fpr = (good >= t).mean()
    cost = 1000 * (defect_rate * (1 - recall) * cost_miss + (1 - defect_rate) * fpr * cost_scrap)
    print(f"{t:9.2f} {recall:7.1%} {fpr:13.2%} {cost:18,.0f} RUB")
for t in np.arange(0.30, 0.70, 0.005):
    recall = (bad >= t).mean(); fpr = (good >= t).mean()
    cost = 1000 * (defect_rate * (1 - recall) * cost_miss + (1 - defect_rate) * fpr * cost_scrap)
    if best is None or cost < best[1]: best = (t, cost, recall, fpr)
t, cost, recall, fpr = best
manual = 1000 * defect_rate * 0.10 * cost_miss
print(f"\nbest threshold {t:.3f}: recall {recall:.1%}, false rejects {fpr:.2%}, {cost:,.0f} RUB per 1,000 parts")
print(f"manual inspection (10% of defects missed): {manual:,.0f} RUB per 1,000 parts in shipped defects alone")
```

```text
threshold  recall  false reject  cost per 1,000 parts
     0.35   99.2%        25.24%             37,743 RUB
     0.40   96.8%         9.96%             17,201 RUB
     0.45   91.6%         3.06%             11,218 RUB
     0.50   84.4%         0.66%             13,450 RUB
     0.55   69.6%         0.06%             24,408 RUB
     0.60   53.6%         0.00%             37,120 RUB
     0.65   38.0%         0.00%             49,600 RUB

best threshold 0.455: recall 91.2%, false rejects 2.60%, 10,862 RUB per 1,000 parts
manual inspection (10% of defects missed): 8,000 RUB per 1,000 parts in shipped defects alone
```

Because a missed defect costs over 25 times a scrapped good part, the best threshold (about 0.455) accepts 2.6% false rejects to catch 91% of defects. But look at the comparison: that's barely better recall than the human inspectors (90%), and once scrapped good parts are counted, the automatic system costs *more* per 1,000 parts than the shipped defects of manual inspection (10,862 versus 8,000 RUB, although the manual figure leaves out the inspectors' wages). With scores that overlap this much, the model isn't ready to replace people on its own. Two changes help: a **review station** for borderline parts (an operator checks the 0.40–0.50 band instead of scrapping), which removes most false-reject cost and lets you lower the threshold to catch more defects; and **better separation** of scores, usually through imaging (the low-angle light for scratches) and more training data rather than a different model. These estimates are only as good as the validation data: defects in it must resemble future defects, and 250 examples leave real uncertainty.

## Rolling out

- **Shadow mode** for 2–4 weeks: the system decides but people still inspect; compare decisions and measure real recall and false rejects.
- **Gradual handover**: automatic accept of clearly good parts, human review of the rest.
- **Ongoing**: weekly review of a random sample, retraining when products or lighting change, alarms on drift.

## Common mistakes

- **Starting with the model** before fixing lighting and camera placement.
- **Supervised training with a handful of defect examples.**
- **Thresholds chosen by accuracy** rather than costs.
- **No shadow period** before trusting the system.
- **Ignoring operators**, who know the defects and must trust the system.

## Try it

Six months later, false rejects suddenly double. What could cause it and how would you investigate?

Possible answer: input drift: lighting ageing or a failed lamp, a dirty lens, camera moved slightly, a new material supplier with a different surface finish, a firmware update changing exposure. Check monitoring dashboards (brightness, focus, score distributions, when the change started), compare current images with reference images, inspect heat maps of rejected parts, talk to operators about process changes; fix the physical cause first, then recalibrate or retrain on the new normal if the change is legitimate.

## Summary

- Inspection systems start with imaging (resolution, lighting), then combine classical measurement and learned (often anomaly-detection) models.
- Set thresholds from business costs of misses and false rejects, with a human loop for borderline cases.
- Roll out in shadow mode, hand over gradually and monitor for drift.

## Key terms

- **Anomaly detection:** Learning what normal looks like and flagging deviations.
- **Dome lighting:** Diffuse illumination that reduces reflections.
- **Shadow mode:** Running a system alongside the current process without acting.
- **False reject:** A good part classified as defective.
- **Expected cost:** Average cost per decision, weighting errors by their cost.
