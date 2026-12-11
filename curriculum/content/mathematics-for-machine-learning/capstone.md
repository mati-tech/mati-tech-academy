---
title: "Capstone: build and explain a classifier from first principles"
kind: capstone
submit: [link, text]
points: 100
minutes: 900
---

## The brief

Build a classifier using only NumPy (no scikit-learn or deep learning library for the model itself), and explain every mathematical step. The result shows you understand what machine learning libraries do inside: a strong portfolio piece for ML, data science and research roles.

## Data

Choose a real binary or multi-class dataset with at least 500 examples and at least 4 numeric features, for example scikit-learn's `load_breast_cancer`, the Wine Quality data (UCI), or an open dataset from your field. You may use scikit-learn or pandas only to **load** the data and as a **comparison** at the end. State the source and licence.

## Requirements

1. **Explore:** describe the features with means, standard deviations and a correlation matrix; comment on any strongly correlated features and on class balance.
2. **Model:** implement logistic regression (binary) or softmax regression (multi-class) from scratch: model, loss (cross-entropy) and gradients. Derive the gradient in your report and verify it numerically.
3. **Optimise:** implement mini-batch gradient descent and at least one of momentum or Adam. Compare them with loss curves, and justify your learning rate and batch size.
4. **Regularise:** add L2 regularisation, explain its link to a prior (MAP), and choose its strength using a validation set.
5. **Evaluate:** report test accuracy and log loss with 95% confidence intervals (formula and bootstrap), a confusion matrix, and a comparison with scikit-learn's `LogisticRegression` on the same split.
6. **Probabilities:** check whether your predicted probabilities are calibrated (for example, group predictions into bins and compare the average prediction with the observed rate), and use Bayes' theorem to discuss what a positive prediction means if the class were much rarer in real use.
7. **Extend (choose one):** a small neural network with one hidden layer and hand-written backpropagation; or a Naive Bayes classifier compared with your model; or a bootstrap study of how coefficients vary.

## What to hand in

1. A link to a repository or notebook with clean, commented code that runs from start to finish.
2. A report (in the repository) of 6–10 pages: the mathematics (with derivations), experiments, results with uncertainty, and a reflection on what you learned and what you would do next.

## How it's graded

| Criterion | Points |
| --- | --- |
| Exploration with correct statistics and sensible comments | 10 |
| Correct from-scratch model, derived and numerically checked gradients | 20 |
| Optimisers implemented and compared with justified settings | 15 |
| Regularisation chosen on validation data and linked to MAP | 10 |
| Evaluation with confidence intervals and a fair scikit-learn comparison | 15 |
| Calibration and base-rate discussion | 10 |
| Extension completed and explained | 10 |
| Report clarity and reflection | 10 |
