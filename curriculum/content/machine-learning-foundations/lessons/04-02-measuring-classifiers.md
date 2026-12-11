---
title: Measuring classifiers
module: 4
position: 2
minutes: 30
objectives:
  - "Read a confusion matrix: true and false positives and negatives"
  - Compute and interpret precision, recall and F1
  - Explain why accuracy misleads with imbalanced classes
  - Choose a threshold and metric that match the costs of errors
skills: [ml-model-evaluation]
sources:
  - title: "scikit-learn: Metrics and scoring: classification metrics"
    url: https://scikit-learn.org/stable/modules/model_evaluation.html#classification-metrics
  - title: "Google Machine Learning Crash Course"
    url: https://developers.google.com/machine-learning/crash-course
---

## Why this matters

Accuracy, the share of correct predictions, sounds like the obvious measure. But a fraud detector that never flags anything can be 99% accurate and completely useless. Classifiers make **two different kinds of mistakes**, and they usually have very different costs. Knowing how to separate and measure them is essential for building systems people can trust.

## The confusion matrix

For a binary classifier, pick the **positive class**: the thing you're trying to detect (malignant, fraud, spam). Every prediction then falls into one of four boxes:

| | Predicted negative | Predicted positive |
| --- | --- | --- |
| **Actually negative** | True negative (TN) | **False positive (FP)**: a false alarm |
| **Actually positive** | **False negative (FN)**: a miss | True positive (TP) |

Here's the breast cancer model from lesson 4.1, with **malignant as the positive class** (1), as a screening test would treat it:

```python
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

data = load_breast_cancer()
# Make "malignant" the positive class (1), as in a screening test
X, y = data.data, (data.target == 0).astype(int)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=0, stratify=y)
model = make_pipeline(StandardScaler(), LogisticRegression()).fit(X_train, y_train)
pred = model.predict(X_test)
print(confusion_matrix(y_test, pred))
print(classification_report(y_test, pred, target_names=["benign", "malignant"], digits=3))
```

```text
[[90  0]
 [ 2 51]]
              precision    recall  f1-score   support

      benign      0.978     1.000     0.989        90
   malignant      1.000     0.962     0.981        53

    accuracy                          0.986       143
   macro avg      0.989     0.981     0.985       143
weighted avg      0.986     0.986     0.986       143
```

(The accuracy here, 98.6%, differs from lesson 4.1's 95.8% because flipping the labels changes which samples the stratified split puts in the test set. With only 143 test samples, a different split can easily move accuracy by a few points, which is one reason lesson 5.1 introduces cross-validation.)

scikit-learn's `confusion_matrix` puts actual classes in rows and predicted classes in columns, in label order (0 then 1):

- 90 benign tumours correctly called benign (TN), 0 benign tumours flagged as malignant (FP).
- **2 malignant tumours missed** (FN), 51 malignant tumours caught (TP).

## Precision, recall and F1

- **Precision** = TP / (TP + FP): of everything flagged positive, how much really was? "When it raises an alarm, can I trust it?" Here: 51 / (51 + 0) = 1.000.
- **Recall** (also called sensitivity, or the true positive rate) = TP / (TP + FN): of all real positives, how many were caught? "Does it find them?" Here: 51 / (51 + 2) = 0.962.
- **F1 score**: the harmonic mean of precision and recall, 2 × P × R / (P + R), one number that's high only when both are high. Here 0.981.

The report shows these for each class; "support" is how many test examples each class has. The model never raises a false alarm, but it misses 2 of 53 malignant tumours (3.8%). For a screening tool, those 2 misses matter far more than the overall 98.6% accuracy suggests.

## Choosing a threshold

You can trade precision for recall by changing the decision threshold (lesson 4.1):

```python
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

data = load_breast_cancer()
X, y = data.data, (data.target == 0).astype(int)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=0, stratify=y)
model = make_pipeline(StandardScaler(), LogisticRegression()).fit(X_train, y_train)
proba = model.predict_proba(X_test)[:, 1]
for threshold in (0.5, 0.3, 0.1):
    pred = (proba >= threshold).astype(int)
    print(threshold, round(precision_score(y_test, pred), 3), round(recall_score(y_test, pred), 3))
```

```text
0.5 1.0 0.962
0.3 0.895 0.962
0.1 0.828 1.0
```

Lowering the threshold to 0.1 catches **every** malignant tumour (recall 1.0) at the cost of more false alarms (precision falls to 0.828: about 1 in 6 flagged tumours is actually benign and gets an unnecessary follow-up). Whether that's the right trade is a **medical and ethical decision**, not a technical one; your job is to show the options clearly.

Note: we chose this threshold by looking at the test set, just to illustrate. In a real project, choose it with cross-validation on the training data (lesson 5.1), then confirm on the test set.

## The accuracy trap

```python
import numpy as np
from sklearn.metrics import accuracy_score, recall_score

# 1,000 card payments, 10 of them fraud (1). A "model" that says "not fraud" every time:
y_true = np.array([1] * 10 + [0] * 990)
y_pred = np.zeros(1000, dtype=int)
print(accuracy_score(y_true, y_pred), recall_score(y_true, y_pred))
```

```text
0.99 0.0
```

99% accuracy, 0% recall: it never catches a single fraud. When one class is rare (**imbalanced** data: fraud, rare diseases, defects), accuracy is dominated by the common class and says almost nothing. Use precision, recall, F1, or metrics based on probabilities, and always compare with the "always predict the common class" baseline.

## Which metric?

| Situation | Focus on |
| --- | --- |
| Missing a positive is very costly (cancer screening, fraud) | Recall, with acceptable precision |
| False alarms are very costly (spam filter deleting real email, wrongly blocking a customer) | Precision |
| Both matter, classes imbalanced | F1, or look at precision and recall together |
| Balanced classes, similar error costs | Accuracy is fine |
| You'll choose a threshold later, or rank cases | Probability-based metrics such as ROC AUC (see scikit-learn's metrics guide) |

## Common mistakes

- **Reporting only accuracy,** especially with imbalanced classes.
- **Mixing up which class is positive.** Precision and recall depend on it.
- **Reading the confusion matrix the wrong way round.** In scikit-learn, rows are actual, columns predicted.
- **Tuning the threshold on the test set.**

## Try it

A spam filter is tested on 200 emails: 40 are spam. It flags 30 emails, of which 25 really are spam.

1. Fill in TP, FP, FN and TN.
2. Compute precision and recall.
3. Users hate losing real email. Which metric should the team watch most closely?

Possible answers: 1. TP = 25, FP = 5, FN = 15 (40 − 25 spam emails not flagged), TN = 155 (160 real emails, minus the 5 wrongly flagged). 2. Precision = 25/30 ≈ 0.833; recall = 25/40 = 0.625. 3. Precision: a false positive sends a real email to spam.

## Summary

- The confusion matrix splits predictions into TP, FP, FN and TN; in scikit-learn, rows are actual and columns predicted.
- Precision: how trustworthy alarms are. Recall: how many positives are found. F1 balances both.
- Accuracy misleads on imbalanced data; always check the common-class baseline.
- Lowering the threshold raises recall and lowers precision; choose based on the real costs of each error, using training data.

## Key terms

- **Confusion matrix:** A table of actual versus predicted classes.
- **False positive:** A negative example wrongly predicted as positive (a false alarm).
- **False negative:** A positive example wrongly predicted as negative (a miss).
- **Precision:** TP / (TP + FP).
- **Recall:** TP / (TP + FN).
- **F1 score:** The harmonic mean of precision and recall.
- **Imbalanced data:** Data where one class is much rarer than another.
