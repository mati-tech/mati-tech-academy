---
title: "Case study: a churn model from notebook to production"
module: 6
position: 1
minutes: 45
objectives:
  - Plan a production ML system
  - Apply the full MLOps lifecycle
  - Measure business impact
skills: [ml-reproducibility-pipelines, ml-model-deployment, ml-monitoring-governance]
sources:
  - title: "Google: Rules of Machine Learning"
    url: https://developers.google.com/machine-learning/guides/rules-of-ml
  - title: "Kohavi, Tang, Xu: Trustworthy Online Controlled Experiments"
    url: https://www.cambridge.org/core/books/trustworthy-online-controlled-experiments/D97B26382EB0EB2DC2019A7A7B518F59
  - title: "Google Cloud: MLOps continuous delivery and automation pipelines"
    url: https://cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning
---

## Why this matters

Each lesson so far covered one piece. Real projects combine them under constraints: limited time, imperfect data, a business that wants results, not AUC. This case study follows a telecom company's churn model from a promising notebook to a monitored production system, including the decision that matters most: does the model actually save customers and money?

## The situation

A data scientist's notebook predicts which mobile customers will leave next month with AUC 0.81. The retention team can call 2,000 customers a month and offer a discount costing 15 per accepted offer; a retained customer is worth about 240 in future margin. Leadership asks: "Should we put it in production?"

## The plan

| Lifecycle step | Decision |
|---|---|
| Reproducibility | Move code from the notebook into a package; DVC-tracked monthly snapshots; MLflow tracking; pinned environment |
| Data validation | Expectations on the customer and usage tables; block training on failure |
| Pipeline | Monthly Airflow DAG: validate → features (point-in-time, as of the 1st) → train → evaluate vs champion with slice rules → register |
| Serving | **Batch** scoring on the 1st of each month into a table read by the call centre tool (no real-time need) |
| Rollout | Shadow month, then an **A/B test**: random half of high-risk customers get calls, half don't |
| Monitoring | Input drift (PSI), score distribution, data quality, monthly AUC once churn is known, retention campaign results |
| Governance | Model card; check that offers aren't systematically withheld from protected groups; contact rules respected |

## Measuring business impact

AUC doesn't pay the bills; prevented churn does. The A/B test compares churn among high-risk customers who were called with those who weren't, and the example computes the impact and a confidence interval:

```python
import numpy as np
rng = np.random.default_rng(60)
n_each = 1000                                         # high-risk customers per group in the A/B month
p_control, p_treated = 0.31, 0.24                     # true churn rates (unknown to us)
control = rng.random(n_each) < p_control
treated = rng.random(n_each) < p_treated
c, t = control.mean(), treated.mean()
diff = c - t
se = np.sqrt(c * (1 - c) / n_each + t * (1 - t) / n_each)
lo, hi = diff - 1.96 * se, diff + 1.96 * se
print(f"churn: not called {c:.1%}, called {t:.1%}; reduction {diff:.1%} (95% CI {lo:.1%} to {hi:.1%})")
calls_per_month, offer_cost, accept_rate, value = 2000, 15, 0.35, 240
saved = calls_per_month * diff
cost = calls_per_month * accept_rate * offer_cost
print(f"per month: ~{saved:.0f} customers kept, value {saved * value:,.0f}, offer cost {cost:,.0f}, net {saved * value - cost:,.0f}")
print(f"worst case (lower CI): net {calls_per_month * lo * value - cost:,.0f}")
```

```text
churn: not called 32.0%, called 26.3%; reduction 5.7% (95% CI 1.7% to 9.7%)
per month: ~114 customers kept, value 27,360, offer cost 10,500, net 16,860
worst case (lower CI): net -2,223
```

The calls reduce churn among high-risk customers by about six percentage points, and the expected net value is clearly positive. But the confidence interval is wide: at its pessimistic end the campaign would lose a little money. The honest recommendation is to continue (the expected value is good and the downside is small) while running the test for another month or two to narrow the interval, rather than declaring victory. That's the answer leadership needs. Without the control group, you couldn't separate the model's effect from customers who would have stayed anyway.

## What went wrong along the way (and how MLOps caught it)

- **Month 2**: a billing system migration renamed a column; data validation blocked training and alerted the data owner before any bad model was built.
- **Month 4**: PSI alerts on "contract type" after a new 24-month plan launched; the triggered retrain included the new category and passed the champion gate.
- **Month 7**: the score distribution shifted upward overnight; investigation found a timezone bug in the feature job (calls counted twice), fixed in the pipeline, not by retraining.
- **Month 9**: the model card review found that customers on a social tariff received fewer offers; the business changed offer rules for that tariff.

## Common mistakes

- **Shipping because AUC is high** without a business case.
- **Ignoring uncertainty** in experiment results.
- **Building real-time serving** for a monthly decision.
- **No control group**, so impact can't be measured.
- **Retraining to "fix" pipeline bugs.**
- **Forgetting the people side**: call centre workflow, contact rules, fairness.

## Try it

After six months, the model's AUC is stable but campaign savings have fallen by half. What might be happening?

Possible answer: the model may still rank risk well, but the intervention works less: customers may have learned to threaten leaving to get discounts, competitors may have matched the offer, or the call centre may be calling customers who can't be persuaded (high risk but low "uplift"). Investigate with the A/B data by segment; consider an **uplift model** that predicts who responds to the offer rather than who's at risk; review offer design with the business.

## Summary

- A production ML system combines reproducibility, validation, pipelines, an appropriate serving pattern, safe rollout, monitoring and governance.
- Business impact is measured with controlled experiments, not offline metrics; confidence intervals show the range of outcomes.
- MLOps practices catch data, drift and pipeline problems early, and governance reviews catch unfair outcomes.

## Key terms

- **A/B test:** A randomised comparison of two treatments.
- **Control group:** The group that doesn't receive the treatment.
- **Confidence interval:** A range likely to contain the true effect.
- **Uplift model:** A model predicting the effect of an intervention on each individual.
- **Business case:** The expected value of a model compared with its costs.
