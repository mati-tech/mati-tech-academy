---
title: Preparing data with pipelines
module: 2
position: 3
minutes: 30
objectives:
  - Fill in missing values with an imputer
  - Scale numerical features with StandardScaler
  - Turn categories into numbers with one-hot encoding
  - Combine preparation and model in a Pipeline, so nothing leaks from test data
skills: [ml-data-preparation]
sources:
  - title: "scikit-learn: Pipelines and composite estimators"
    url: https://scikit-learn.org/stable/modules/compose.html
  - title: "scikit-learn: Preprocessing data"
    url: https://scikit-learn.org/stable/modules/preprocessing.html
  - title: "scikit-learn: Imputation of missing values"
    url: https://scikit-learn.org/stable/modules/impute.html
---

## Why this matters

Real data is messy: values are missing, numbers are on wildly different scales, and many columns contain text categories rather than numbers. Most models can't handle any of that directly. Preparing the data is unavoidable, and doing it **wrong** is one of the most common ways to get results that look great and then fail in production. scikit-learn's **pipelines** make the correct way the easy way.

## Three common preparation steps

### 1. Missing values: imputation

Most models refuse missing values (`NaN`). Options: drop rows (wasteful, and it can bias your data if values are missing for a reason), or **impute**: fill each gap with a sensible value. `SimpleImputer(strategy="median")` fills numerical gaps with the column's median; `strategy="most_frequent"` suits categories.

### 2. Scaling

Models based on distances (k-NN) or on gradual optimisation (logistic regression, neural networks) work much better when features are on similar scales. **Standardisation** transforms each feature to have mean 0 and standard deviation 1:

```python
import numpy as np
from sklearn.preprocessing import StandardScaler

X = np.array([[25, 30000], [40, 90000], [55, 60000]], dtype=float)
scaled = StandardScaler().fit_transform(X)
print(np.round(scaled, 3))
print(np.round(scaled.mean(axis=0), 3), np.round(scaled.std(axis=0), 3))
```

```text
[[-1.225 -1.225]
 [ 0.     1.225]
 [ 1.225  0.   ]]
[0. 0.] [1. 1.]
```

Age and income now live on the same scale: each value says how many standard deviations it is above or below the average. (Tree-based models, lesson 4.3, don't need scaling, but it rarely hurts.)

### 3. Categories: one-hot encoding

A column like `plan` with values "basic", "standard", "premium" can't go into a model as text. Numbering them 0, 1, 2 would wrongly suggest an order and equal spacing. **One-hot encoding** creates one 0/1 column per category: a "premium" customer gets `plan_basic = 0`, `plan_premium = 1`, `plan_standard = 0`.

## fit on training data only

Every preparation step **learns** something from data: the imputer learns medians, the scaler learns means and standard deviations, the encoder learns which categories exist. These must be learned from the **training data only**, then applied unchanged to test data and to real future data. If you scale using the whole dataset before splitting, information about the test set leaks into training, and your test score becomes too optimistic. This is a form of **data leakage** (lesson 6.1).

The scikit-learn pattern:

- `fit(X_train)`: learn the step's parameters from training data.
- `transform(X)`: apply them to any data.
- `fit_transform(X_train)`: both at once, for training data.

Doing this by hand for several steps is error-prone. A **pipeline** does it automatically.

## Pipelines and ColumnTransformer

A `Pipeline` chains steps; the last one is usually a model. Calling `fit` on the pipeline fits every step in order on the training data; calling `predict` applies the fitted steps, then the model. A `ColumnTransformer` applies different preparation to different columns.

Here's a complete example with made-up customer data, including missing values and a categorical column:

```python
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

# Did the customer renew their subscription? (made-up data)
df = pd.DataFrame({
    "age":     [25, 41, np.nan, 35, 52, 29, 46, 38],
    "monthly": [300, 990, 450, 300, np.nan, 450, 990, 300],
    "plan":    ["basic", "premium", "standard", "basic", "premium", "standard", "premium", "basic"],
    "renewed": [0, 1, 1, 0, 1, 0, 1, 0],
})
X = df.drop(columns="renewed")
y = df["renewed"]

numeric = ["age", "monthly"]
categorical = ["plan"]
prep = ColumnTransformer([
    ("num", Pipeline([("impute", SimpleImputer(strategy="median")),
                      ("scale", StandardScaler())]), numeric),
    ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
])
model = Pipeline([("prep", prep), ("clf", LogisticRegression())])
model.fit(X, y)

print(prep.get_feature_names_out().tolist())
print(np.round(prep.transform(X)[:2], 2))
new = pd.DataFrame({"age": [30], "monthly": [990], "plan": ["premium"]})
print(model.predict(new))
```

```text
['num__age', 'num__monthly', 'cat__plan_basic', 'cat__plan_premium', 'cat__plan_standard']
[[-1.6  -0.83  1.    0.    0.  ]
 [ 0.37  1.68  0.    1.    0.  ]]
[1]
```

- Numerical columns are imputed with the median, then scaled; `plan` is one-hot encoded into three columns.
- The first customer (25, 300, basic) became `[-1.6, -0.83, 1, 0, 0]`: young, cheap plan, basic.
- `handle_unknown="ignore"` means a category never seen in training (a new "family" plan, say) becomes all zeros instead of crashing.
- The whole pipeline predicts from raw data: give it a DataFrame with the original columns, and it prepares and predicts in one step. That's also what you'll save and deploy (lesson 6.2).

With only 8 rows, this is a demonstration of the mechanics, not a model you should trust. In real use, you'd fit the pipeline on `X_train` and evaluate on `X_test`; the pipeline guarantees every preparation step is learned from training data only.

## Common mistakes

- **Scaling or imputing before splitting.** Test information leaks into training. Put preparation inside a pipeline.
- **Label-encoding categories as 0, 1, 2 for linear or distance-based models.** It invents an order. Use one-hot encoding.
- **Forgetting `handle_unknown="ignore"`.** New categories in real data then crash the model.
- **Dropping every row with a missing value.** You may lose much of your data and bias what remains.

## Try it

1. A feature "city" has 4 values: Moscow, Kazan, Sochi, Tomsk. How many columns does one-hot encoding create?
2. Why must the scaler be fitted on training data only?
3. Which step(s) in the example pipeline learn something from the data?

Possible answers: 1. Four, one per city. 2. Otherwise its means and standard deviations include test data, so information about the test set leaks into training and the test score is too optimistic. 3. The imputer (medians), the scaler (means and standard deviations), the encoder (the list of categories) and the logistic regression (its coefficients).

## Summary

- Impute missing values, scale numerical features, and one-hot encode categories.
- Every preparation step learns from data, so it must be fitted on training data only.
- `Pipeline` chains preparation and model; `ColumnTransformer` handles different column types; the whole pipeline is fitted, evaluated and deployed as one object.

## Key terms

- **Imputation:** Filling in missing values.
- **Standardisation:** Rescaling a feature to mean 0 and standard deviation 1.
- **One-hot encoding:** Representing a category as a set of 0/1 columns, one per category.
- **Pipeline:** A chain of preparation steps and a model, fitted and used as one.
- **ColumnTransformer:** Applies different transformations to different columns.
