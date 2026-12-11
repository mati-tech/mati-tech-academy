---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Follow a complete, honest machine learning workflow
  - Show the course outcomes in a final quiz
skills: [ml-supervised-learning, ml-model-evaluation, ml-data-preparation, ml-unsupervised-learning, responsible-ml]
sources:
  - title: "scikit-learn User Guide"
    url: https://scikit-learn.org/stable/user_guide.html
  - title: "scikit-learn: Common pitfalls and recommended practices"
    url: https://scikit-learn.org/stable/common_pitfalls.html
  - title: "Google Machine Learning Crash Course"
    url: https://developers.google.com/machine-learning/crash-course
---

## You've reached the end

You started by training a flower classifier in ten lines. Now you can prepare messy data, train and interpret regression and classification models, measure them with the right metrics, compare and tune them fairly, find structure without labels, and recognise leakage and bias. This lesson reviews the course with one complete workflow; then a final quiz checks that it has stuck, and the capstone puts everything together.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. What ML is | Explain learning from examples and when ML fits; tell supervised, unsupervised and reinforcement learning, and regression and classification, apart; train a first model and compare it with a baseline |
| 2. Data | Explore data with pandas; separate features and labels; split honestly (stratified, by time or group); impute, scale and encode inside pipelines |
| 3. Regression | Fit and interpret linear regression; use MAE, RMSE and R²; recognise under- and overfitting; regularise with Ridge |
| 4. Classification | Use logistic regression probabilities and thresholds; read confusion matrices; choose precision, recall or F1; use trees, forests and k-NN |
| 5. Selection and unsupervised | Cross-validate; tune with GridSearchCV without touching the test set; cluster with k-means; reduce dimensions with PCA |
| 6. In practice | Prevent leakage; check performance by group; write model cards; save pipelines safely; make work reproducible |

## The workflow in one example

```python
from sklearn.datasets import load_wine
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_wine(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y)

candidates = {
    "logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
    "forest": RandomForestClassifier(n_estimators=200, random_state=0),
}
for name, model in candidates.items():
    scores = cross_val_score(model, X_train, y_train, cv=5)
    print(name, round(scores.mean(), 3))

best = candidates["logistic"].fit(X_train, y_train)
print(round(best.score(X_test, y_test), 3))
```

```text
logistic 0.985
forest 0.962
1.0
```

1. **One split**, stratified, with a fixed seed; the test set is put aside.
2. **Candidates compared with cross-validation on the training set only**, with preparation inside pipelines.
3. **The winner** (logistic regression, 0.985 mean CV accuracy) is refitted on the whole training set.
4. **One final test evaluation:** 1.0, all 45 test wines correct. With such a small test set, a perfect score is possible but shouldn't be over-interpreted; the CV estimate of about 98–99% is the more realistic expectation.

In a real project you'd add a baseline, the right metric for the problem, a look at errors and at groups, and a model card.

## Five ideas to remember

1. **Define the problem and the metric first.** What exactly are you predicting, for whom, and what does a mistake cost?
2. **Honest evaluation beats clever models.** Keep the test set untouched; use cross-validation; compare with a baseline.
3. **Pipelines prevent leakage.** Every preparation step is learned from training data only.
4. **Complexity must be earned.** Start simple; add complexity only when cross-validation shows it helps.
5. **Models affect people.** Check performance by group, document limits, and keep humans involved in serious decisions.

## A checklist for any ML project

| Step | Question |
| --- | --- |
| Problem | Is ML needed? What's the label, the metric, and the cost of each error? |
| Data | Where did it come from? Is it representative? Missing values, duplicates, leaks? |
| Split | Random, stratified, by time or by group? Test set put aside? |
| Baseline | What does the simplest approach score? |
| Models | Pipelines, compared with cross-validation, tuned on training data only |
| Evaluation | One test evaluation; the right metrics; errors examined; results by group |
| Delivery | Saved pipeline, recorded versions, README, model card, monitoring plan |

## Where to go next

This course is the starting point for several paths in this Academy. **Deep learning** extends these ideas to neural networks for images, sound and text; **natural language processing** and **building applications with large language models** apply them to language; **MLOps** covers deployment and monitoring at scale; and **statistics** and **linear algebra** deepen the mathematics underneath. scikit-learn's own User Guide and examples are excellent for going further with every model in this course.

## Summary

- You can carry a machine learning problem from definition to a documented, honestly evaluated model.
- The final quiz below covers all six modules; then build the capstone.

## Key terms

- **Workflow:** The ordered steps of a machine learning project, from problem definition to monitoring.
- **Model selection:** Choosing between candidate models and settings using validation results.
