---
title: Experiments in computing
module: 4
position: 3
minutes: 30
objectives:
  - Design fair benchmarks and ML evaluations
  - Report variability and baselines
  - Avoid data leakage and overclaiming
skills: [research-data-analysis, research-design-methods]
sources:
  - title: "Kapoor and Narayanan (2023): Leakage and the reproducibility crisis in ML-based science"
    url: https://doi.org/10.1016/j.patter.2023.100804
  - title: "NeurIPS paper checklist"
    url: https://neurips.cc/public/guides/PaperChecklist
  - title: "ACM SIGPLAN empirical evaluation checklist"
    url: https://github.com/SIGPLAN/empirical-evaluation
---

## Why this matters

Computer science research often rests on experiments: "our algorithm is 30% faster", "our model beats the state of the art". These claims are easy to get wrong through noisy measurements, weak baselines, a single lucky random seed or test data leaking into training. Reviewers increasingly check for exactly these problems.

## Benchmarks and performance experiments

- **Fix and report the environment**: hardware, OS, compiler or interpreter version and flags, library versions.
- **Warm up**, then run **many repetitions**; report the median or mean with a measure of spread (IQR, CI), not a single run.
- Control noise: close other programs, pin CPU frequency where possible, randomise run order.
- Use **representative workloads**, several datasets or inputs, and sizes.
- Compare against **strong, fairly tuned baselines**, and tune your own method no more than the baselines.

## ML evaluation

- Split data into **train, validation and test** sets; tune on validation; evaluate on the test set **once** at the end.
- Report results over **several random seeds** (at least 3–5) with mean and standard deviation or CI.
- Choose **metrics** that match the problem (F1 or AUC for imbalanced classes, not accuracy alone) and report baselines, including simple ones (majority class, linear model).
- Run **ablations**: remove components one at a time to show what each contributes.

```python
import numpy as np
from sklearn.datasets import make_classification
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import RandomForestClassifier

rng = np.random.default_rng(0)
X_noise = rng.normal(size=(100, 5000))           # 100 samples, 5000 features of pure noise
y_noise = rng.integers(0, 2, size=100)           # random labels: true accuracy is 50%

# LEAKY: choose the 20 "best" features using ALL data, then cross-validate
X_sel = SelectKBest(f_classif, k=20).fit_transform(X_noise, y_noise)
leaky = cross_val_score(LogisticRegression(max_iter=1000), X_sel, y_noise, cv=5).mean()
# CORRECT: feature selection inside the pipeline, refit on each training fold only
pipe = make_pipeline(SelectKBest(f_classif, k=20), LogisticRegression(max_iter=1000))
correct = cross_val_score(pipe, X_noise, y_noise, cv=5).mean()
print(f"noise data, leaky evaluation:   {leaky:.0%} accuracy")
print(f"noise data, correct evaluation: {correct:.0%} accuracy")

X, y = make_classification(n_samples=600, n_features=20, n_informative=5, random_state=1)
scores = [cross_val_score(RandomForestClassifier(n_estimators=50, random_state=s), X, y, cv=5).mean() for s in range(5)]
print("random forest over 5 seeds:", [f"{s:.3f}" for s in scores], f"mean {np.mean(scores):.3f} ± {np.std(scores):.3f}")
majority = max(np.mean(y), 1 - np.mean(y))
print(f"majority-class baseline: {majority:.3f}")
```

```text
noise data, leaky evaluation:   85% accuracy
noise data, correct evaluation: 48% accuracy
random forest over 5 seeds: ['0.873', '0.878', '0.878', '0.882', '0.887'] mean 0.880 ± 0.004
majority-class baseline: 0.505
```

On pure noise, the leaky evaluation reports a good-looking accuracy far above chance, while the correct one stays near 50%. Kapoor and Narayanan found leakage like this in hundreds of published ML-based studies across many fields.

## Forms of leakage

- **Preprocessing on all data** (scaling, feature selection, imputation) before splitting.
- **Duplicates or near-duplicates** across train and test (the same patient, the same code file, augmented copies).
- **Temporal leakage**: training on the future to predict the past; split by time for forecasting.
- **Target leakage**: features that encode the answer (a "refund issued" flag when predicting complaints).
- **Tuning on the test set**, or reusing a public benchmark's test set for hundreds of model choices.

## Reporting honestly

- State exactly what was compared, under which conditions, and what wasn't tested.
- Separate **statistically meaningful** differences from noise (a 0.2% gain within seed variation isn't an improvement).
- Release **code, configurations and trained models** where possible.
- Follow venue checklists (NeurIPS, ACM artifact evaluation badges).

## Common mistakes

- **Single runs** and single seeds.
- **Weak or untuned baselines.**
- **Leakage** through preprocessing or duplicates.
- **Cherry-picking datasets** where the method wins.
- **Claiming general superiority** from one benchmark.

## Try it

A paper claims a new sorting implementation is "25% faster" based on one run sorting 1 million random integers on the author's laptop. List four improvements to the experiment.

Possible answer: repeat many runs after warm-up and report the median with spread; test several input sizes and distributions (sorted, reversed, many duplicates, real-world data); compare against well-tuned standard implementations (for example `std::sort`, pdqsort) built with the same compiler flags; report hardware and software versions and release the benchmark code.

## Summary

- Benchmarks need controlled environments, repetitions, spread, representative workloads and strong baselines.
- ML evaluation needs clean splits, multiple seeds, suitable metrics, simple baselines and ablations.
- Data leakage produces impressive but false results; keep every preprocessing step inside training folds and report honestly.

## Key terms

- **Baseline:** A reference method to compare against.
- **Ablation study:** Removing components to measure their contribution.
- **Data leakage:** Information from outside the training data influencing the model or its evaluation.
- **Held-out test set:** Data used only once for final evaluation.
- **Warm-up:** Initial runs discarded so caches and JIT compilers stabilise.
