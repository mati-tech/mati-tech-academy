---
title: AI safety, ethics and governance
module: 5
position: 3
minutes: 45
objectives:
  - Identify risks of AI systems
  - Assess fairness
  - Apply governance frameworks
skills: [ai-evaluation-responsible-use]
sources:
  - title: "NIST: AI Risk Management Framework (AI RMF 1.0)"
    url: https://www.nist.gov/itl/ai-risk-management-framework
  - title: "European Commission: AI Act, regulatory framework for AI"
    url: https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai
  - title: "Barocas, Hardt and Narayanan: Fairness and Machine Learning (free online)"
    url: https://fairmlbook.org/
---

## Why this matters

AI systems make or support decisions about loans, jobs, medical care, policing, content people see and information they trust. When they fail, the harm can be large, fast and hard to notice: biased decisions repeated at scale, unsafe advice, privacy breaches, manipulation, or systems pursuing goals in unintended ways. Responsible AI isn't a separate discipline from building AI: it's part of doing the job properly, and increasingly it's required by law (such as the EU AI Act) and by customers.

## Kinds of risk

- **Fairness and discrimination**: different error rates or outcomes for groups, often inherited from historical data.
- **Safety and reliability**: wrong outputs in high-stakes settings; brittleness outside the training distribution.
- **Privacy**: training on or revealing personal data; inference of sensitive attributes.
- **Security**: adversarial examples, prompt injection, data poisoning, model theft.
- **Transparency and accountability**: decisions people can't understand or contest.
- **Misuse**: deception, fraud, disinformation, dangerous capabilities.
- **Societal effects**: jobs, concentration of power, environmental cost of training and running models.
- **Advanced AI risks**: researchers and AI developers also study how to keep increasingly capable systems aligned with human intentions and under meaningful control.

## Measuring fairness

There are several fairness definitions, and they can conflict: **demographic parity** (equal approval rates), **equal opportunity** (equal true positive rates for qualified people), **equalised odds** (equal true and false positive rates), **calibration** (a score means the same probability in each group). The example simulates a loan model where historical data under-represents qualified applicants in group B, and measures several metrics, then shows what group-specific thresholds change:

```python
import numpy as np
rng = np.random.default_rng(11); n = 20000
group = rng.random(n) < 0.3                                    # True = group B (30%)
ability = rng.normal(0, 1, n)                                  # true ability to repay, same distribution in both groups
repays = rng.random(n) < 1 / (1 + np.exp(-(1.5 * ability + 0.5)))
credit_history = ability + rng.normal(0, 0.6, n) - 0.5 * group  # group B has thinner credit files: a biased proxy
score = 1 / (1 + np.exp(-(1.5 * credit_history + 0.5)))
def report(label, approve):
    out = []
    for g, name in [(False, "A"), (True, "B")]:
        m = group == g
        rate = approve[m].mean(); tpr = approve[m & repays].mean(); fpr = approve[m & ~repays].mean()
        out.append(f"{name}: approved {rate:.0%}, approved among repayers {tpr:.0%}, among non-repayers {fpr:.0%}")
    print(f"{label:28} " + " | ".join(out))
report("single threshold 0.6", score > 0.6)
thr = np.where(group, 0.45, 0.6)
report("group thresholds 0.6 / 0.45", score > thr)
for g, name in [(False, "A"), (True, "B")]:
    m = (group == g) & (score > 0.55) & (score < 0.65)
    print(f"calibration check, group {name}: of applicants scored 0.55-0.65, {repays[m].mean():.0%} actually repay")
```

```text
single threshold 0.6         A: approved 52%, approved among repayers 69%, among non-repayers 29% | B: approved 36%, approved among repayers 51%, among non-repayers 15%
group thresholds 0.6 / 0.45  A: approved 52%, approved among repayers 69%, among non-repayers 29% | B: approved 49%, approved among repayers 66%, among non-repayers 26%
calibration check, group A: of applicants scored 0.55-0.65, 58% actually repay
calibration check, group B: of applicants scored 0.55-0.65, 71% actually repay
```

With one threshold, qualified applicants in group B (those who would repay) are approved much less often than in group A, because the credit-history feature understates their ability: the equal-opportunity gap is large, even though group membership isn't an input. The calibration check shows the cause: a given score means a higher repayment probability for group B. Lowering B's threshold narrows the gap but raises B's approvals of people who won't repay; every option trades one fairness criterion against others, and some (such as group-specific thresholds) may be restricted by law. The right fix is often better data (here, a less biased measure of creditworthiness), decided with domain, legal and affected stakeholders, not just a metric.

## Governance frameworks

- **NIST AI RMF** (USA, voluntary): *Govern, Map, Measure, Manage* risks across the AI lifecycle.
- **EU AI Act**: risk-based regulation in force since August 2024, with obligations phasing in over several years: prohibited practices (such as social scoring), strict requirements for high-risk systems (risk management, data governance, documentation, human oversight, accuracy and robustness), transparency duties (telling people they're interacting with AI, labelling synthetic content) and obligations for general-purpose AI models.
- **ISO/IEC 42001**: an AI management system standard organisations can certify against.
- Practical tools: **model cards** and **datasheets**, impact assessments, human oversight and appeal processes, incident reporting, red-teaming, monitoring.

## Common mistakes

- **"We removed the protected attribute, so it's fair"** (proxies remain).
- **One fairness metric** chosen without discussing trade-offs.
- **No human oversight or appeal** for consequential decisions.
- **Ethics review only at launch**, not throughout the lifecycle.
- **Ignoring the people affected** in design and evaluation.

## Try it

A city plans to use AI to prioritise building inspections. Which risks would you assess, and what safeguards would you propose?

Possible answer: risks: biased prioritisation if past inspections focused on certain neighbourhoods (feedback loops), missing dangerous buildings in under-inspected areas, lack of transparency to owners, errors from outdated data. Safeguards: evaluate prioritisation against outcomes across neighbourhoods; include random inspections to measure and correct bias; keep inspectors' judgement and the ability to override; document the model (model card), publish criteria, allow owners to contest; monitor results and run an impact assessment with residents; follow applicable rules (in the EU, check whether it's a high-risk use under the AI Act).

## Summary

- AI risks include unfairness, unsafety, privacy and security harms, opacity, misuse and societal effects.
- Fairness has several definitions that conflict; measure group error rates and calibration, and fix causes in data and design.
- Governance frameworks (NIST AI RMF, EU AI Act, ISO/IEC 42001) structure risk management with documentation, oversight and monitoring.

## Key terms

- **Demographic parity:** Equal positive-decision rates across groups.
- **Equal opportunity:** Equal true positive rates across groups.
- **Calibration:** Scores meaning the same probability for each group.
- **Proxy variable:** A feature correlated with a protected attribute.
- **Model card:** Documentation of a model's purpose, performance and limitations.
