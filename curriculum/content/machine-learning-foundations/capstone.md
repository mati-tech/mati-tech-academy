---
title: "Capstone: an end-to-end machine learning project"
kind: capstone
submit: [link, text]
points: 100
minutes: 900
---

## The brief

Take a real prediction problem from definition to a documented, honestly evaluated model, the way a professional team would. The result is a portfolio project that shows employers you can do the whole job, not just call `fit`.

## Choose your data

Pick **one** dataset with at least 500 rows and at least 6 features:

- a public dataset you're allowed to use, for example from the UCI Machine Learning Repository, OpenML (available in scikit-learn through `fetch_openml`), or an open government data portal; or
- data from your own work or studies that you have permission to use, with personal data removed.

State the source and licence in your README. Avoid datasets that identify real people. If you use scikit-learn's built-in toy datasets, use one not covered in detail in the lessons (for example `fetch_openml` data), so the project is your own work.

## Requirements

1. **Problem definition** (in the README): what you predict, who would use it, whether it's regression or classification, which metric matters most and why (the cost of each type of error), and what would count as "good enough".
2. **Exploration:** shape, feature types, missing values, label distribution, at least two plots, and anything suspicious you found, with what you did about it.
3. **Honest split:** a test set put aside at the start (stratified, by time or by group, as appropriate, and justified).
4. **Baseline:** a `DummyClassifier` or `DummyRegressor` result.
5. **Pipeline:** preparation (imputation, scaling, encoding as needed) inside a scikit-learn `Pipeline` with a `ColumnTransformer`.
6. **Model comparison:** at least **three** model types, compared with cross-validation on the training set, using your chosen metric.
7. **Tuning:** `GridSearchCV` or `RandomizedSearchCV` on at least one model, with the search space and results reported.
8. **Final evaluation:** your chosen model evaluated **once** on the test set, with the appropriate metrics (for classification, a confusion matrix and precision/recall; for regression, MAE, RMSE and R²) and a comparison with the CV estimate and the baseline.
9. **Error analysis:** examine at least 10 of the worst errors or misclassifications and describe any patterns. If your data has a sensible grouping (region, category, size band…), report your metric by group.
10. **Leakage check:** a short section listing each feature and confirming it would be available at prediction time.
11. **Delivery:** the trained pipeline saved with `joblib`; a `predict.py` script that loads it and predicts for a CSV of new rows; a `requirements.txt`; fixed random seeds throughout.
12. **Model card** (`MODEL_CARD.md`): intended use and uses to avoid, data, evaluation (including by group, if possible), limitations and risks, maintenance.

## What to hand in

- A link to a public GitHub repository with the notebook or scripts, `README.md`, `MODEL_CARD.md`, `predict.py`, `requirements.txt` and an example input CSV (no private data; large data files can be described with download instructions instead).
- As text: a summary of your results (5–8 sentences) and a reflection (6–10 sentences): what surprised you in the data, the decision you found hardest, and what you would do with another month.

## How it's graded

| Criterion | Points |
| --- | --- |
| Clear problem definition, with a metric chosen for the real costs of errors | 8 |
| Thorough exploration, with problems found and handled | 10 |
| Correct, justified split and a baseline | 8 |
| Preparation inside a pipeline, with no leakage | 12 |
| Three model types compared fairly with cross-validation | 12 |
| Hyperparameter search done correctly on training data | 8 |
| One honest test evaluation with appropriate metrics and comparisons | 10 |
| Error analysis and results by group | 10 |
| Leakage check | 4 |
| Working saved pipeline and `predict.py`, reproducible setup | 8 |
| Model card: complete and honest | 10 |

## Hints

- Write the problem definition first, and don't change the metric after seeing results.
- Get a baseline and one simple pipeline working end to end before trying fancy models.
- Keep a results table in your README as you go: model, settings, CV score, notes.
- If a result looks too good, look for leakage before celebrating.
- "The model isn't good enough for this use" is an acceptable, professional conclusion if your evidence shows it. Explain why and what would be needed.
