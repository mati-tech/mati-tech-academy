---
title: Classify wines
kind: homework
submit: text
points: 15
minutes: 45
---

## Task

scikit-learn's **wine** dataset (`load_wine`) has 178 wines from three growers, with 13 chemical measurements each.

1. Load it and print the shape of `X`, the feature names, the class names, and how many wines belong to each class (`np.bincount(y)`).
2. Split it into training and test sets (25% test, `random_state=42`, `stratify=y`).
3. Train a `DummyClassifier(strategy="most_frequent")` and report its test accuracy.
4. Train `KNeighborsClassifier` with `n_neighbors` = 1, 5 and 15, and report each test accuracy.
5. You'll notice k-NN on this dataset is less accurate than on iris. Look at the feature values with `X.min(axis=0)` and `X.max(axis=0)`. Which feature has by far the largest numbers? In two or three sentences, explain why that could hurt a model that uses **distances** (think back to lesson 1.3 of the Linear Algebra course, or just about what "distance" means when one column is in the thousands and another below 1).
6. Optional: try `make_pipeline(StandardScaler(), KNeighborsClassifier())` from `sklearn.pipeline` and `sklearn.preprocessing`, and report the accuracy. (Lesson 2.3 explains scaling properly.)

## What to hand in

Your code, its output and your explanation for step 5, as text.

## How it's graded

| Criterion | Points |
| --- | --- |
| Data loaded and described correctly | 3 |
| Correct split and baseline accuracy | 3 |
| Three k-NN models trained and compared | 4 |
| Correct identification of the large-scale feature (proline) and a clear explanation of why it dominates distances | 5 |
