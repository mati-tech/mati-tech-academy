---
title: Loss functions
module: 5
position: 1
minutes: 30
objectives:
  - Compute MSE, MAE and Huber loss and compare their sensitivity to outliers
  - Compute binary and categorical cross-entropy
  - Explain why cross-entropy suits classification better than accuracy or MSE
  - Choose a loss for a task
skills: [optimisation-for-ml]
sources:
  - title: "scikit-learn: Metrics and scoring"
    url: https://scikit-learn.org/stable/modules/model_evaluation.html
  - title: "PyTorch documentation: Loss functions"
    url: https://pytorch.org/docs/stable/nn.html#loss-functions
---

## Why this matters

The loss function defines what "good" means for a model: training does nothing but make it small. Choose the wrong loss and the model faithfully optimises the wrong thing: predictions pulled around by outliers, or a classifier that's overconfident. Knowing a few standard losses covers most real projects.

## Regression losses

For true values y and predictions ŷ over n examples:

- **Mean squared error (MSE):** (1/n) Σ (yᵢ − ŷᵢ)². Squares errors, so big errors dominate.
- **Mean absolute error (MAE):** (1/n) Σ |yᵢ − ŷᵢ|. Every unit of error counts the same: more robust to outliers.
- **Huber loss:** squared for small errors, absolute for large ones (beyond a threshold δ): a compromise.

```python
import numpy as np

y = np.array([10.0, 12.0, 11.0, 13.0, 12.0])
good = np.array([10.5, 11.5, 11.0, 12.5, 12.5])
one_outlier = np.array([10.5, 11.5, 11.0, 12.5, 32.0])   # one prediction off by 20

def mse(y, p): return np.mean((y - p) ** 2)
def mae(y, p): return np.mean(np.abs(y - p))
def huber(y, p, delta=1.0):
    e = np.abs(y - p)
    return np.mean(np.where(e <= delta, 0.5 * e ** 2, delta * (e - 0.5 * delta)))

for name, p in [("good", good), ("one outlier", one_outlier)]:
    print(f"{name:12s} MSE = {mse(y, p):7.2f}  MAE = {mae(y, p):5.2f}  Huber = {huber(y, p):5.2f}")
```

Output:

```text
good         MSE =    0.20  MAE =  0.40  Huber =  0.10
one outlier  MSE =   80.15  MAE =  4.30  Huber =  3.98
```

One bad prediction multiplies MSE by about 400 but MAE by about 10. A model trained with MSE will work hard to reduce such large errors, which is good if they matter (big mistakes are costly) and bad if they come from faulty data.

A useful fact: the constant that minimises MSE is the **mean** of the data; the constant that minimises MAE is the **median**.

## Binary cross-entropy

A classifier outputs a probability p that the label is 1. **Binary cross-entropy** (log loss) for one example is:

L = −[y·ln(p) + (1 − y)·ln(1 − p)]

If y = 1, the loss is −ln(p): near 0 when p is close to 1, and huge when the model confidently says p ≈ 0.

```python
import numpy as np

for p in [0.99, 0.9, 0.6, 0.5, 0.1, 0.01]:
    print(f"true label 1, predicted p = {p}: loss = {-np.log(p):.3f}")
```

Output:

```text
true label 1, predicted p = 0.99: loss = 0.010
true label 1, predicted p = 0.9: loss = 0.105
true label 1, predicted p = 0.6: loss = 0.511
true label 1, predicted p = 0.5: loss = 0.693
true label 1, predicted p = 0.1: loss = 2.303
true label 1, predicted p = 0.01: loss = 4.605
```

Cross-entropy rewards **calibrated confidence**: being sure and right costs almost nothing, being sure and wrong costs a lot.

## Categorical cross-entropy

For K classes, with predicted probabilities from softmax (lesson 1.2) and the true class c:

L = −ln(p_c)

Only the probability given to the correct class matters. Averaged over examples, this is the standard loss for multi-class classifiers and for language models predicting the next word.

## Why not accuracy or MSE for classification?

- **Accuracy** changes in jumps (a prediction is right or wrong), so its gradient is zero almost everywhere: gradient descent can't use it. It's a good **metric** to report, but a poor **loss** to train with.
- **MSE on probabilities** with a sigmoid output gives weak gradients when the model is confidently wrong, so learning is slow. Cross-entropy combined with sigmoid or softmax gives the simple gradient p − y, which stays large when the model is badly wrong.

Lesson 5.2 shows that cross-entropy isn't arbitrary: it follows from maximum likelihood.

## Choosing a loss

| Task | Typical loss |
| --- | --- |
| Regression, large errors are costly | MSE |
| Regression with outliers or heavy-tailed noise | MAE or Huber |
| Binary classification | Binary cross-entropy |
| Multi-class classification | Categorical cross-entropy |
| Imbalanced classes | Weighted cross-entropy (or focal loss) |

## Common mistakes

- **Taking ln(0)** when a model outputs exactly 0 or 1; libraries clip probabilities to a tiny range like [1e-15, 1 − 1e-15].
- **Training with the metric** (accuracy, F1) instead of a smooth loss.
- **Applying softmax twice**, for example in the model and again inside a loss function that expects raw scores (PyTorch's `CrossEntropyLoss` expects raw scores, "logits").
- **Using MSE blindly** on data full of outliers.

## Try it

1. Three examples have true labels [1, 0, 1] and predicted probabilities [0.8, 0.3, 0.6]. Compute the average binary cross-entropy.
2. A 3-class model gives probabilities [0.7, 0.2, 0.1] and the true class is the second. What's the loss? And if the true class were the first?

Possible answers: 1. (−ln 0.8 − ln 0.7 − ln 0.6)/3 = (0.223 + 0.357 + 0.511)/3 ≈ 0.364. 2. −ln(0.2) ≈ 1.609; for the first class, −ln(0.7) ≈ 0.357.

## Summary

- MSE punishes big errors; MAE and Huber are robust to outliers.
- Binary and categorical cross-entropy are −ln(probability of the true class), averaged.
- Accuracy is a metric, not a trainable loss; cross-entropy gives useful gradients.
- Match the loss to the task and the cost of mistakes.

## Key terms

- **MSE / MAE:** Mean squared / mean absolute error.
- **Huber loss:** A loss that's quadratic for small errors and linear for large ones.
- **Cross-entropy (log loss):** −ln of the probability assigned to the true class.
- **Logits:** Raw model scores before sigmoid or softmax.
- **Calibration:** How well predicted probabilities match observed frequencies.
