---
title: Gradient descent from scratch
kind: homework
submit: text
points: 20
minutes: 120
---

## Task

Use any small real dataset with one numeric feature and a numeric target (for example scikit-learn's `load_diabetes`, using the `bmi` feature and the target), or generate data with `y = 3x + 2 + noise`.

1. Standardise the feature (mean 0, standard deviation 1).
2. Write `loss(w, b)` (MSE) and `gradient(w, b)` by hand, and verify the gradient numerically at two points.
3. Implement gradient descent. Record the loss at every step.
4. Run it with at least four learning rates, including one too small and one that diverges. Plot (or print every 10 steps) the loss curves, and choose a good rate.
5. Compare your final w and b with `np.polyfit(x, y, 1)`.
6. Repeat step 4 **without** standardising. What changes? Explain why in a short paragraph.

## What to hand in

Your code, the gradient check, the loss curves or tables, your comparison with polyfit and your explanations.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct loss and gradient, numerically checked | 5 |
| Working gradient descent with recorded losses | 4 |
| Learning-rate experiment with sound conclusions | 5 |
| Agreement with polyfit | 2 |
| Clear explanation of the effect of scaling | 4 |
