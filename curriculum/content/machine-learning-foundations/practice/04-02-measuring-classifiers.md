---
title: Evaluate a screening model properly
kind: homework
submit: text
points: 20
minutes: 60
---

## Task

Use the breast cancer dataset with **malignant as the positive class** (`y = (data.target == 0).astype(int)`), split 75/25 with `random_state=7` and `stratify=y`.

1. Train a `DummyClassifier(strategy="most_frequent")` and a pipeline `StandardScaler → LogisticRegression`. For both, print the confusion matrix and the classification report.
2. Explain, in your own words and for a doctor who isn't a programmer, what the logistic regression's numbers mean: how many malignant tumours it misses, how many false alarms it raises, and what precision and recall say.
3. Explain why the dummy model's accuracy is not 0, and why its recall for malignant is.
4. Using `predict_proba`, compute precision and recall for malignant at thresholds 0.5, 0.4, 0.3, 0.2 and 0.1. Present them in a small table.
5. Suppose the clinic says: "We must catch at least 98% of malignant tumours, and we'd like as few false alarms as possible." Which threshold from your table meets that? (Remember the warning in the lesson: you're choosing on the test set for practice. Say what you'd do differently in a real project.)
6. In 2–3 sentences: who should make the final decision about the threshold, and why isn't it purely a technical choice?

## What to hand in

Your code, outputs, threshold table and answers, as text.

## How it's graded

| Criterion | Points |
| --- | --- |
| Both models trained; confusion matrices and reports shown | 4 |
| Clear plain-language explanation for a non-programmer | 5 |
| Correct explanation of the dummy model's accuracy and zero recall | 3 |
| Correct threshold table | 4 |
| A threshold chosen against the requirement, with the test-set caveat | 2 |
| Thoughtful answer about who decides and why | 2 |
