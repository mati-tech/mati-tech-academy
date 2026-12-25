---
title: Object detection
module: 4
position: 1
minutes: 40
objectives:
  - Explain bounding boxes and anchors
  - Compute IoU and apply non-maximum suppression
  - Compare one-stage and two-stage detectors
skills: [visual-recognition-models]
sources:
  - title: "Ren et al. (2015): Faster R-CNN"
    url: https://arxiv.org/abs/1506.01497
  - title: "Ultralytics YOLO documentation"
    url: https://docs.ultralytics.com/
  - title: "Carion et al. (2020): End-to-end object detection with transformers (DETR)"
    url: https://arxiv.org/abs/2005.12872
---

## Why this matters

Classification says *what* is in an image; detection says *what and where*, for every object: each pedestrian and car for a driver-assistance system, each person in a shop for footfall counting, each defect on a weld, each animal in a camera-trap photo. Detection outputs (boxes with classes and confidence scores) feed tracking, counting, measurement and robot grasping.

## Boxes, scores and IoU

A detection is a box (often `x1, y1, x2, y2` or centre plus width and height), a class and a confidence score. **Intersection over union (IoU)** measures overlap between two boxes: area of intersection / area of union, from 0 (no overlap) to 1 (identical). It's used to match predictions with ground truth (commonly IoU ≥ 0.5 counts as correct) and to remove duplicates.

## Non-maximum suppression

Detectors usually propose many overlapping boxes for the same object. **NMS** keeps the highest-scoring box and removes others that overlap it by more than a threshold, then repeats:

```python
import numpy as np

def iou(a, b):
    x1, y1 = max(a[0], b[0]), max(a[1], b[1]); x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x2 - x1) * max(0, y2 - y1)
    area = lambda r: (r[2] - r[0]) * (r[3] - r[1])
    return inter / (area(a) + area(b) - inter)

def nms(boxes, scores, thr=0.5):
    order = list(np.argsort(scores)[::-1]); keep = []
    while order:
        i = order.pop(0); keep.append(i)
        order = [j for j in order if iou(boxes[i], boxes[j]) < thr]
    return keep

boxes = np.array([[100, 100, 200, 220], [105, 95, 205, 215], [98, 110, 190, 225],   # person A, 3 proposals
                  [150, 110, 250, 225], [155, 108, 255, 230],                       # person B, overlapping A
                  [400, 50, 460, 110]])                                             # a third object
scores = np.array([0.92, 0.88, 0.75, 0.81, 0.79, 0.60])
print("IoU of the two best A proposals:", round(iou(boxes[0], boxes[1]), 2))
print("IoU between person A and person B:", round(iou(boxes[0], boxes[3]), 2))
for thr in (0.5, 0.15):
    print(f"NMS threshold {thr}: keep boxes {[int(i) for i in nms(boxes, scores, thr)]}")
```

```text
IoU of the two best A proposals: 0.84
IoU between person A and person B: 0.31
NMS threshold 0.5: keep boxes [0, 3, 5]
NMS threshold 0.15: keep boxes [0, 5]
```

With threshold 0.5, NMS keeps one box per person and the third object. Set the threshold too low (0.15) and it deletes person B, because people standing close together overlap. Crowded scenes need care: higher thresholds, Soft-NMS, or detectors that don't need NMS (DETR-style, recent YOLO versions trained to output one box per object).

## Detector families

| Family | Idea | Examples | Trade-off |
|---|---|---|---|
| **Two-stage** | Propose regions, then classify and refine each | Faster R-CNN, Mask R-CNN | Accurate, slower |
| **One-stage, anchor-based** | Predict boxes relative to predefined **anchor** shapes at every location | SSD, RetinaNet (focal loss), YOLOv5 | Fast |
| **One-stage, anchor-free** | Predict object centres or points and box sizes directly | FCOS, CenterNet, YOLOv8 and later | Fast, simpler |
| **Transformer-based** | Set prediction with learned queries, no NMS | DETR, RT-DETR | End-to-end, strong accuracy |
| **Open-vocabulary** | Detect classes described in text | OWL-ViT, Grounding DINO, YOLO-World | No retraining for new classes, less precise |

Most use a pretrained backbone with a **feature pyramid** so small and large objects are detected at different scales.

## Building a detector for your task

1. Define classes and annotation rules (how tight are boxes? partially visible objects?).
2. Annotate a few hundred to a few thousand images with a tool (CVAT, Label Studio), with review for consistency.
3. Fine-tune a pretrained detector (for example a YOLO or RT-DETR model) at a resolution where your smallest objects are still several pixels wide.
4. Evaluate with mean average precision (lesson 5.2) per class and per object size; inspect false positives and misses.
5. Tune the confidence threshold for the deployment's costs.

## Common mistakes

- **Inconsistent annotations** (some boxes tight, some loose; some occluded objects labelled, some not).
- **Downscaling until small objects vanish.**
- **One NMS threshold for crowded and sparse scenes.**
- **Mixing box formats** (x1y1x2y2 versus xywh, pixels versus normalised).
- **Evaluating only overall mAP**, missing weak classes.

## Try it

Two boxes: A = (0, 0, 10, 10), B = (5, 5, 15, 15). Compute their IoU.

Possible answer: intersection is (5, 5)–(10, 10) = 5 × 5 = 25; each box has area 100; union = 100 + 100 − 25 = 175; IoU = 25 / 175 ≈ 0.14.

## Summary

- Detectors output boxes with classes and scores; IoU measures overlap for matching and suppression.
- NMS removes duplicate boxes; its threshold trades duplicates against deleting nearby objects.
- Two-stage, one-stage (anchor-based or anchor-free), transformer and open-vocabulary detectors trade accuracy, speed and flexibility; fine-tune pretrained ones on consistent annotations.

## Key terms

- **Bounding box:** A rectangle locating an object.
- **IoU:** Intersection over union.
- **NMS:** Non-maximum suppression.
- **Anchor:** A predefined reference box shape.
- **Feature pyramid:** Multi-scale feature maps for different object sizes.
- **Open-vocabulary detection:** Detecting classes given as text.
