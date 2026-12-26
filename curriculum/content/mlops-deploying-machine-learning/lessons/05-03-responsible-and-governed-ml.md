---
title: Responsible and governed ML
module: 5
position: 3
minutes: 40
objectives:
  - Document models with model cards
  - Check fairness and explainability
  - Meet regulatory expectations
skills: [ml-monitoring-governance]
sources:
  - title: "Mitchell et al.: Model cards for model reporting (FAT* 2019)"
    url: https://arxiv.org/abs/1810.03993
  - title: "EU Artificial Intelligence Act (Regulation (EU) 2024/1689)"
    url: https://eur-lex.europa.eu/eli/reg/2024/1689/oj
  - title: "NIST AI Risk Management Framework"
    url: https://www.nist.gov/itl/ai-risk-management-framework
---

## Why this matters

Models increasingly make or shape decisions about people: loans, insurance prices, job applications, medical triage, fraud blocks. A model can be accurate overall and still treat a group unfairly, rely on a feature nobody should use, or be impossible to explain to a customer or regulator. Laws now require governance for many such systems (the EU AI Act's obligations for high-risk systems, sector rules in banking and insurance, anti-discrimination law), and frameworks such as the NIST AI RMF set expectations. Governance built into the MLOps pipeline makes these checks routine rather than a last-minute scramble.

## Governance in the lifecycle

- **Before building**: purpose, users, affected people, risk level, data rights, and whether ML is appropriate at all.
- **Data**: provenance, consent and legal basis, representativeness, sensitive attributes (kept for testing fairness even if not used as features).
- **Evaluation**: performance and error rates per group; explainability; robustness.
- **Documentation**: a **model card** (purpose, data, metrics overall and by group, limitations, ethical considerations) and **datasheets** for datasets.
- **Approval and oversight**: sign-off by accountable owners; human review for high-impact decisions; channels for people to contest decisions.
- **Monitoring**: fairness and performance by group over time; incident process.

## Checking fairness

Common group metrics compare outcomes across groups defined by a sensitive attribute:

- **Selection rate** (share approved) and the **disparate impact ratio** (lowest group's rate ÷ highest; below 0.8 is the "four-fifths" warning level from US employment guidance).
- **Equal opportunity**: true positive rates (approving people who would repay) should be similar.
- **Calibration** within groups: a predicted 20% risk should mean 20% in each group.

These criteria can conflict mathematically when base rates differ, so choosing which matters is a policy decision, made with legal and domain experts, not a purely technical one.

## A fairness check and model card

The example trains a loan approval model on synthetic data where a proxy feature (postcode area) correlates with a group attribute that isn't used as a feature, then checks group metrics and writes a model card summary:

```python
import numpy as np, pandas as pd, json
from sklearn.linear_model import LogisticRegression
rng = np.random.default_rng(50)
n = 20000
group = rng.choice(["A", "B"], n, p=[0.7, 0.3])
area = np.where(group == "B", rng.choice([1, 2], n, p=[0.8, 0.2]), rng.choice([1, 2], n, p=[0.2, 0.8]))   # proxy for group
income = rng.normal(np.where(group == "B", 38, 42), 10, n)
repays = (rng.random(n) < 1 / (1 + np.exp(-(-3 + 0.08 * income)))).astype(int)                      # truth depends on income only
hist_approved = (rng.random(n) < np.where(area == 1, 0.45, 0.75)).astype(int)                         # biased past decisions
X = pd.DataFrame({"income": income, "area": area})
def report(model_name, approve):
    rows = {}
    for g in ["A", "B"]:
        m = group == g
        rows[g] = {"selection_rate": approve[m].mean(), "tpr": approve[m & (repays == 1)].mean()}
    di = min(r["selection_rate"] for r in rows.values()) / max(r["selection_rate"] for r in rows.values())
    eo = abs(rows["A"]["tpr"] - rows["B"]["tpr"])
    print(f"{model_name:38} selection A {rows['A']['selection_rate']:.0%} B {rows['B']['selection_rate']:.0%}  "
          f"disparate impact {di:.2f}  TPR gap {eo:.2f}  {'FAIL' if di < 0.8 else 'ok'}")
    return di, eo
mimic = LogisticRegression().fit(X, hist_approved)                       # trained to copy past decisions
report("trained on past approvals (income+area)", mimic.predict_proba(X)[:, 1] > 0.5)
outcome = LogisticRegression().fit(X[["income"]], repays)                # trained on repayment, area dropped
p = outcome.predict_proba(X[["income"]])[:, 1]
di, eo = report("trained on repayment (income only)", p > np.quantile(p, 0.4))
card = {"model": "loan-approval 2.0", "intended_use": "rank applications for human review; not for automatic rejection",
        "training_data": "applications 2023-2025 with 12-month repayment outcomes", "excluded_features": ["area (proxy for protected group)"],
        "fairness": {"disparate_impact": round(di, 2), "tpr_gap": round(eo, 2), "groups_tested": ["A", "B"]},
        "limitations": ["income data self-reported", "new-to-credit applicants under-represented"], "owner": "credit risk team", "review_due": "2027-06"}
print(json.dumps(card, indent=1))
```

```text
trained on past approvals (income+area) selection A 80% B 19%  disparate impact 0.24  TPR gap 0.61  FAIL
trained on repayment (income only)     selection A 65% B 49%  disparate impact 0.76  TPR gap 0.12  FAIL
{
 "model": "loan-approval 2.0",
 "intended_use": "rank applications for human review; not for automatic rejection",
 "training_data": "applications 2023-2025 with 12-month repayment outcomes",
 "excluded_features": [
  "area (proxy for protected group)"
 ],
 "fairness": {
  "disparate_impact": 0.76,
  "tpr_gap": 0.12,
  "groups_tested": [
   "A",
   "B"
  ]
 },
 "limitations": [
  "income data self-reported",
  "new-to-credit applicants under-represented"
 ],
 "owner": "credit risk team",
 "review_due": "2027-06"
}
```

The model trained to imitate past decisions learned the biased pattern through the postcode proxy, even though the group attribute was never a feature, and fails the four-fifths check. Training on actual repayment outcomes and dropping the proxy narrows the gap a lot (disparate impact 0.24 to 0.76), but it still falls below 0.8, so the model can't simply be approved. What remains reflects real income differences between the groups in this data, and whether to accept it, adjust thresholds or change the product is exactly the kind of trade-off governance must decide openly and document. The model card records the intended use, what was excluded and why, the fairness results and limitations, so reviewers and regulators can see the reasoning.

## Explainability

Global explanations (feature importance, partial dependence, SHAP summaries) help reviewers understand what drives the model; local explanations (SHAP values, counterfactuals: "approved if income were 3,000 higher") support explanations to individuals and the right to contest decisions. Simpler, interpretable models are often preferable for high-stakes decisions when they perform nearly as well.

## Common mistakes

- **Removing the sensitive attribute and assuming fairness** (proxies remain).
- **Training on biased historical decisions** as labels.
- **No group-level evaluation.**
- **Model cards written once** and never updated.
- **Treating fairness metric choice as purely technical.**

## Try it

A hiring tool screens CVs. HR says "we don't use gender, so it's fair". What would you check?

Possible answer: selection rates and error rates by gender (and other protected attributes, collected for testing with consent) to measure disparate impact; proxies such as gaps in employment, certain clubs, colleges or wording; whether the labels came from past hiring decisions that may encode bias; explanations of top features; legal requirements (in the EU, recruitment AI is high-risk under the AI Act, requiring risk management, data governance, human oversight and documentation). Recommend human review of all decisions, regular audits and a model card.

## Summary

- Governance covers purpose and risk, data provenance, group evaluation, documentation, approval, oversight and monitoring.
- Fairness metrics (selection rates, disparate impact, equal opportunity, calibration) reveal group differences; proxies can carry bias even without sensitive features.
- Model cards and explanations make models reviewable and accountable; regulations such as the EU AI Act formalise these duties.

## Key terms

- **Model card:** A document describing a model's purpose, performance, limitations and ethics.
- **Disparate impact:** A ratio of selection rates between groups.
- **Proxy variable:** A feature correlated with a sensitive attribute.
- **Equal opportunity:** Similar true positive rates across groups.
- **Explainability:** Methods to understand why a model predicts what it does.
