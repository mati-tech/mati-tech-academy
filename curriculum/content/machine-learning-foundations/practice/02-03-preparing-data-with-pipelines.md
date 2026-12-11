---
title: A pipeline for messy data
kind: homework
submit: text
points: 20
minutes: 60
---

## Task

Create this made-up dataset of 12 gym members (or a similar one of your own with at least 12 rows):

```python
import numpy as np
import pandas as pd

df = pd.DataFrame({
    "age":        [22, 35, 41, np.nan, 29, 50, 33, 27, 45, np.nan, 38, 24],
    "visits":     [12, 2, 8, 1, 15, 3, np.nan, 10, 4, 9, 2, 14],
    "membership": ["monthly", "yearly", "yearly", "monthly", "monthly", "yearly",
                   "monthly", "student", "yearly", "student", "monthly", "student"],
    "city":       ["Kazan", "Moscow", "Moscow", "Kazan", "Sochi", "Moscow",
                   "Kazan", "Sochi", "Moscow", "Kazan", "Sochi", "Moscow"],
    "left":       [0, 1, 0, 1, 0, 1, 1, 0, 0, 0, 1, 0],
})
```

The label `left` says whether the member left within a year.

1. Explore it: shape, missing values per column, class balance.
2. Split into training and test sets (`test_size=0.25`, `random_state=0`, `stratify=y`).
3. Build a pipeline with a `ColumnTransformer`:
   - numerical columns (`age`, `visits`): median imputation, then standard scaling;
   - categorical columns (`membership`, `city`): most-frequent imputation, then one-hot encoding with `handle_unknown="ignore"`;
   - a `LogisticRegression` model at the end.
4. Fit on the training data only. Print the feature names after preparation (`get_feature_names_out`), and the prepared training matrix rounded to 2 decimals.
5. Predict for a new member who is 30, visits 1 time a month, has a "family" membership (a type not in the data) and lives in Tomsk. Explain what the encoder does with "family" and "Tomsk".
6. **Leakage demonstration:** explain in 3–4 sentences what would be wrong if you had computed the medians and scaling from the whole dataset before splitting.

With 12 rows, don't read anything into the accuracy; the point is building the pipeline correctly.

## What to hand in

Your code, its output, and your answers to steps 5 and 6, as text.

## How it's graded

| Criterion | Points |
| --- | --- |
| Exploration and a correct stratified split | 3 |
| Correct `ColumnTransformer` with the right steps for each column type | 6 |
| Fitted on training data only; prepared feature names and matrix shown | 4 |
| Prediction for the new member works; unknown categories explained (all zeros) | 3 |
| Clear explanation of the leakage problem | 4 |
