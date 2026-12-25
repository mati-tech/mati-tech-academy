---
title: Image classification with machine learning
module: 3
position: 1
minutes: 35
objectives:
  - Frame classification problems
  - Train a classifier on image features
  - Read a confusion matrix
skills: [visual-recognition-models]
sources:
  - title: "scikit-learn: Recognizing hand-written digits"
    url: https://scikit-learn.org/stable/auto_examples/classification/plot_digits_classification.html
  - title: "Dalal and Triggs (2005): Histograms of oriented gradients for human detection"
    url: https://ieeexplore.ieee.org/document/1467360
  - title: "scikit-image: Histogram of oriented gradients"
    url: https://scikit-image.org/docs/stable/auto_examples/features_detection/plot_hog.html
---

## Why this matters

Some visual decisions are too varied for hand-written rules: is this X-ray normal, is this leaf diseased, which digit is this, is this product photo acceptable? **Classification** learns a mapping from images to labels from examples. Before deep learning, the standard approach was to compute hand-designed **features** and train a classical classifier on them; it's still a good baseline for small datasets and constrained hardware, and it teaches the evaluation habits you'll need for every model.

## Framing the problem

- **Classes**: mutually exclusive (one label) or multi-label (several tags)?
- **Data**: how many examples per class, how balanced, how representative of real conditions (cameras, lighting, backgrounds)?
- **Metric**: accuracy is fine only for balanced classes with equal error costs; otherwise use per-class precision and recall, F1 or cost-weighted metrics (lesson 5.2).
- **Splits**: train, validation (tuning), test (final, untouched); split by source when images are correlated (same patient, same production batch).

## Features and a classifier

Compare raw pixels with **HOG** (histograms of oriented gradients, which describe local edge directions) on the scikit-learn digits dataset (1,797 images of 8 × 8 pixels):

```python
import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, confusion_matrix
from skimage.feature import hog

digits = load_digits()
X_img, y = digits.images, digits.target
Xtr_img, Xte_img, ytr, yte = train_test_split(X_img, y, test_size=0.3, random_state=0, stratify=y)

def hog_features(imgs):
    return np.array([hog(im, orientations=9, pixels_per_cell=(4, 4), cells_per_block=(1, 1)) for im in imgs])

feats = {"raw pixels": (Xtr_img.reshape(len(Xtr_img), -1), Xte_img.reshape(len(Xte_img), -1)),
         "HOG": (hog_features(Xtr_img), hog_features(Xte_img))}
for fname, (Xtr, Xte) in feats.items():
    for mname, model in [("logistic regression", LogisticRegression(max_iter=5000)), ("SVM (RBF)", SVC(gamma="scale"))]:
        model.fit(Xtr, ytr)
        print(f"{fname:10} {mname:20} test accuracy {accuracy_score(yte, model.predict(Xte)):.3f}  ({Xtr.shape[1]} features)")

best = SVC(gamma="scale").fit(feats["raw pixels"][0], ytr)
cm = confusion_matrix(yte, best.predict(feats["raw pixels"][1]))
print("\nconfusion matrix (rows = true digit, columns = predicted), SVM on raw pixels:")
print(cm)
off = [(cm[i, j], i, j) for i in range(10) for j in range(10) if i != j and cm[i, j]]
print("errors:", ", ".join(f"{i}->{j} x{n}" for n, i, j in sorted(off, reverse=True)))
```

```text
raw pixels logistic regression  test accuracy 0.961  (64 features)
raw pixels SVM (RBF)            test accuracy 0.987  (64 features)
HOG        logistic regression  test accuracy 0.807  (36 features)
HOG        SVM (RBF)            test accuracy 0.850  (36 features)

confusion matrix (rows = true digit, columns = predicted), SVM on raw pixels:
[[54  0  0  0  0  0  0  0  0  0]
 [ 0 55  0  0  0  0  0  0  0  0]
 [ 0  0 53  0  0  0  0  0  0  0]
 [ 0  0  0 54  0  0  0  1  0  0]
 [ 0  0  0  0 52  0  0  0  2  0]
 [ 0  0  0  0  0 55  0  0  0  0]
 [ 0  0  0  0  0  0 54  0  0  0]
 [ 0  0  0  0  0  0  0 54  0  0]
 [ 0  2  0  0  0  0  0  0 49  1]
 [ 0  0  0  0  0  1  0  0  0 53]]
errors: 8->1 x2, 4->8 x2, 9->5 x1, 8->9 x1, 3->7 x1
```

On these tiny, centred, clean images, raw pixels already work very well (98.7% with an SVM) and HOG is clearly worse (85%): with 2 × 2 cells of 4 × 4 pixels there is little gradient structure to describe, and only 36 numbers are left. On larger, real photos with varied position and lighting, raw pixels fail badly and good features (or learned features from CNNs) matter. The confusion matrix shows *which* mistakes happen, which accuracy alone hides.

## Reading a confusion matrix

- **Diagonal**: correct predictions per class.
- **Rows**: what happened to each true class (recall = diagonal / row sum).
- **Columns**: what each prediction really was (precision = diagonal / column sum).
- **Off-diagonal clusters** suggest confusable classes (8 versus 1 or 9, cats versus dogs, benign versus malignant lesions that look alike) and where to collect more data.

## Common mistakes

- **Reporting accuracy on imbalanced data.**
- **Tuning on the test set.**
- **Random splits of correlated images** (frames from the same video in train and test).
- **Training data unlike deployment data** (studio photos versus phone photos).
- **Ignoring class confusions** that matter more than others.

## Try it

A model classifying skin lesions as benign or malignant has 95% accuracy on a test set where 95% of lesions are benign. What do you need to know before trusting it?

Possible answer: 95% is what a model that always says "benign" would get. You need per-class recall and precision (especially recall for malignant: how many cancers are missed), the confusion matrix, performance across skin tones, image sources and clinics, how the test set was collected and split (patients not shared between train and test), and the clinical cost of each error type.

## Summary

- Frame classification with clear classes, representative data, appropriate metrics and correlation-aware splits.
- Classical pipelines compute features (raw pixels, HOG) and train classifiers (logistic regression, SVM); they're useful baselines.
- Confusion matrices reveal which classes are confused; recall and precision come from its rows and columns.

## Key terms

- **Classification:** Assigning labels to images.
- **Feature:** A numeric description of an image used by a model.
- **HOG:** Histogram of oriented gradients.
- **SVM:** Support vector machine.
- **Confusion matrix:** A table of true versus predicted classes.
- **Stratified split:** A split preserving class proportions.
