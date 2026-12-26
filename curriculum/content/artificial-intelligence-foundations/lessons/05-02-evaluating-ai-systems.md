---
title: Evaluating AI systems
module: 5
position: 2
minutes: 45
objectives:
  - Choose metrics and baselines
  - Avoid leakage and overclaiming
  - Evaluate generative systems
skills: [ai-evaluation-responsible-use]
sources:
  - title: "Kapoor and Narayanan: Leakage and the reproducibility crisis in machine-learning-based science (Patterns, 2023)"
    url: https://doi.org/10.1016/j.patter.2023.100804
  - title: "scikit-learn: Metrics and scoring"
    url: https://scikit-learn.org/stable/modules/model_evaluation.html
  - title: "Liang et al.: Holistic evaluation of language models (HELM, 2022)"
    url: https://arxiv.org/abs/2211.09110
---

## Why this matters

"Our AI is 99% accurate" is one of the most common and least informative claims in technology. Accuracy of what, on which data, compared with what, measured how? Poor evaluation has led to medical AI that failed in new hospitals, fraud models that flagged mostly innocent customers, and research results that didn't replicate because information leaked from test data into training (Kapoor and Narayanan found leakage affecting hundreds of published papers across many fields). Evaluation is where AI claims become trustworthy or fall apart.

## Principles

1. **Measure what matters**: the metric should reflect the real cost of each kind of error.
2. **Compare with baselines**: a trivial model, the current process, a simple heuristic.
3. **Test on data like the deployment**: later time periods, new sites, new users.
4. **Prevent leakage**: no information from the test set or the future in training or feature engineering.
5. **Report uncertainty**: confidence intervals, not single numbers.
6. **Look at errors and subgroups**, not just averages.

## Metrics, leakage and uncertainty

The example evaluates a model that predicts equipment failures (about 2.5% of cases), showing why accuracy misleads, how a leaky feature inflates results, and how uncertain a test estimate is:

```python
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score
rng = np.random.default_rng(7); n = 6000
vibration = rng.normal(0, 1, n); temperature = rng.normal(0, 1, n); age = rng.normal(0, 1, n)
risk = -4.6 + 1.2 * vibration + 0.8 * temperature + 0.5 * age
failed = rng.random(n) < 1 / (1 + np.exp(-risk))
repair_ticket = failed & (rng.random(n) < 0.9)            # recorded AFTER the failure: a leaky feature
train, test = np.arange(n) < 4000, np.arange(n) >= 4000
honest = np.c_[vibration, temperature, age]; leaky = np.c_[honest, repair_ticket]
print(f"failure rate {failed.mean():.1%}")
always_ok = np.zeros(test.sum(), bool)
print(f"baseline 'never fails': accuracy {accuracy_score(failed[test], always_ok):.3f}, recall {recall_score(failed[test], always_ok):.2f}")
for name, X in [("honest features", honest), ("with leaky repair-ticket feature", leaky)]:
    m = LogisticRegression(class_weight="balanced", max_iter=1000).fit(X[train], failed[train])
    pred, score = m.predict(X[test]), m.predict_proba(X[test])[:, 1]
    print(f"{name:33} accuracy {accuracy_score(failed[test], pred):.3f}, precision {precision_score(failed[test], pred):.2f}, "
          f"recall {recall_score(failed[test], pred):.2f}, AUC {roc_auc_score(failed[test], score):.3f}")
m = LogisticRegression(class_weight="balanced", max_iter=1000).fit(honest[train], failed[train])
pred = m.predict(honest[test]); y = failed[test]
boot = []
for _ in range(2000):
    idx = rng.integers(0, len(y), len(y)); boot.append(recall_score(y[idx], pred[idx]))
print(f"honest model recall {recall_score(y, pred):.2f}, 95% bootstrap interval {np.percentile(boot, 2.5):.2f} to {np.percentile(boot, 97.5):.2f} "
      f"(only {y.sum()} failures in the test set)")
```

```text
failure rate 2.5%
baseline 'never fails': accuracy 0.982, recall 0.00
honest features                   accuracy 0.750, precision 0.06, recall 0.84, AUC 0.821
with leaky repair-ticket feature  accuracy 0.992, precision 0.70, recall 1.00, AUC 1.000
honest model recall 0.84, 95% bootstrap interval 0.71 to 0.95 (only 37 failures in the test set)
```

The "never fails" baseline gets about 98% accuracy and catches no failures, so accuracy alone is meaningless here. The honest model trades some accuracy for catching most failures, at the price of many false alarms (low precision): whether that's acceptable depends on the cost of an inspection versus a breakdown. The leaky model looks spectacular because the repair ticket is only created after a failure; in deployment that feature isn't available at prediction time, and the performance would vanish. And with only a few dozen failures in the test set, the recall estimate is uncertain by a wide margin: report the interval.

## Evaluating generative AI

Open-ended outputs (answers, summaries, code) need different methods:

- **Task-specific test sets** with reference answers or checks (unit tests for code, exact match for extraction).
- **Rubric-based human evaluation** (correctness, completeness, harmlessness), with several raters and agreement measures.
- **Model-graded evaluation** (an LLM judging outputs against a rubric), validated against human ratings because judges have biases.
- **Red-teaming** for harmful or insecure behaviour; **robustness** to rephrased prompts.
- **Production monitoring**: user feedback, escalation rates, sampled reviews.
- Public **benchmarks** are useful but can be saturated or leaked into training data; evaluate on your own tasks.

## Common mistakes

- **Accuracy on imbalanced data.**
- **Random splits for time-dependent data** (training on the future).
- **Feature leakage** from post-outcome data.
- **Single numbers without intervals or baselines.**
- **Benchmark scores as proof** of performance on your task.

## Try it

A vendor claims their CV-screening AI "predicts job performance with 92% accuracy". What would you ask?

Possible answer: 92% of what, measured how (classification of what outcome, with what base rate)? What baseline does it beat? On whose data (your industry, roles and applicant population, or the vendor's)? How was performance defined, and could the labels reflect past biased decisions? Was the test data separate in time and from different organisations? What are error rates for different groups (gender, age, ethnicity, disability) and the legal implications? Can results be independently audited, and is there a confidence interval?

## Summary

- Choose metrics that reflect real error costs; compare with baselines; report uncertainty.
- Evaluate on data like the deployment, with time-based or site-based splits; prevent leakage.
- Generative systems need task-specific tests, human or validated model grading, red-teaming and monitoring.

## Key terms

- **Precision / recall:** Share of alerts that are correct / share of true cases found.
- **AUC:** Area under the ROC curve, a threshold-free ranking metric.
- **Leakage:** Information unavailable at prediction time influencing training or evaluation.
- **Bootstrap interval:** An uncertainty estimate from resampling the test set.
- **Red-teaming:** Deliberately probing a system for failures and harms.
