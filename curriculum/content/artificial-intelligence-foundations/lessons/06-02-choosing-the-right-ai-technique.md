---
title: Choosing the right AI technique
module: 6
position: 2
minutes: 40
objectives:
  - Match problems to techniques
  - Weigh data, cost and risk
  - Know when not to use AI
skills: [ai-learning-methods, ai-evaluation-responsible-use]
sources:
  - title: "Google: Rules of machine learning (Martin Zinkevich)"
    url: https://developers.google.com/machine-learning/guides/rules-of-ml
  - title: "Sculley et al.: Hidden technical debt in machine learning systems (NeurIPS 2015)"
    url: https://papers.nips.cc/paper/5656-hidden-technical-debt-in-machine-learning-systems
  - title: "scikit-learn: Learning curves"
    url: https://scikit-learn.org/stable/modules/learning_curve.html
---

## Why this matters

With so many AI techniques (and so much enthusiasm for the newest ones), teams often pick a method first and a problem second: a large language model for something a SQL query would answer, deep learning on 500 rows of data, reinforcement learning where a planner would do. The result is cost, complexity and disappointing results. A good engineer starts from the problem, the data and the risks, and chooses the simplest technique that meets the need, including no AI at all.

## Matching problems to techniques

| Problem shape | Good starting points |
|---|---|
| Clear rules known by experts, must be explainable | Rules, decision tables, logic (lesson 3.1) |
| Find a sequence of actions or a plan | Search, planning (lessons 1.3, 2.1) |
| Assign values under constraints (schedules, rosters) | Constraint solvers, optimisation (lesson 2.3) |
| Reason with uncertainty and causes, small data, expert knowledge | Bayesian networks (lesson 3.3) |
| Predict from tabular data with labels | Linear models, gradient-boosted trees (lesson 4.1) |
| Images, audio, raw text at scale | Pre-trained deep networks, fine-tuned (lesson 4.2) |
| Language tasks with varied inputs: drafting, summarising, extracting | LLMs with retrieval and evaluation (lesson 5.1) |
| Sequential decisions with a simulator and clear rewards | Reinforcement learning (lesson 4.3) |

Combinations are normal: a learned model scores options, a solver plans with those scores, rules enforce hard policies, an LLM explains the result to the user.

## How much data is enough?

Learned methods need data, and how much depends on the task. A **learning curve** (validation performance against training-set size) tells you whether collecting more data will help. The example draws one for recognising handwritten digits (scikit-learn's 8×8 digits dataset) with a simple and a more flexible model:

```python
import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import learning_curve
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
X, y = load_digits(return_X_y=True)
sizes = [30, 60, 120, 250, 500, 1000, 1437]
for name, model in [("logistic regression", LogisticRegression(max_iter=2000)), ("random forest", RandomForestClassifier(n_estimators=200, random_state=0))]:
    n, tr, va = learning_curve(model, X / 16, y, train_sizes=sizes, cv=5, shuffle=True, random_state=0)
    print(f"{name}: " + ", ".join(f"{a} -> {b:.2f}" for a, b in zip(n, va.mean(axis=1))))
print(f"(10 classes, so random guessing gives about {1 / 10:.2f}; {len(X)} images in total)")
```

```text
logistic regression: 30 -> 0.67, 60 -> 0.78, 120 -> 0.86, 250 -> 0.89, 500 -> 0.91, 1000 -> 0.92, 1437 -> 0.93
random forest: 30 -> 0.60, 60 -> 0.74, 120 -> 0.83, 250 -> 0.89, 500 -> 0.92, 1000 -> 0.93, 1437 -> 0.94
(10 classes, so random guessing gives about 0.10; 1797 images in total)
```

With a few dozen examples both models already beat guessing by far, but accuracy keeps climbing until several hundred examples, then flattens: beyond that point, more data of the same kind brings little, and improvements must come from better features or models. Drawing this curve early (with a small labelled sample) tells you whether a learned approach is realistic and how much labelling to budget.

## Costs and risks beyond accuracy

- **Data**: availability, labelling cost, privacy, legal basis.
- **Operational cost**: compute (LLM calls per request add up), latency, maintenance; ML systems accumulate "hidden technical debt" in data pipelines and monitoring (Sculley et al., 2015).
- **Explainability and contestability** requirements (credit, hiring, public services).
- **Failure cost**: what happens when the system is wrong, and how often will it be?
- **Change**: how quickly do rules, data or user behaviour change?

## When not to use AI

- A deterministic calculation, a database query or a simple rule solves it.
- There's no data and no expert knowledge to build on.
- Errors would be unacceptable and can't be caught by human review.
- The benefit doesn't justify the cost, risk or loss of transparency.
- Google's "Rules of ML" puts it simply: don't be afraid to launch a product without machine learning; heuristics are a fine first version, and they give you a baseline.

## Common mistakes

- **Technique first, problem second.**
- **Skipping the simple baseline.**
- **Underestimating data and maintenance costs.**
- **LLMs for exact, structured tasks** better done with code.
- **Ignoring explainability requirements** until a regulator or customer asks.

## Try it

For each, suggest a technique and justify it in one line: (a) routing customer emails to five departments, with 50,000 labelled past emails; (b) checking whether an insurance claim meets 12 written policy conditions; (c) scheduling 40 nurses over a month; (d) answering open questions about a 300-page product manual.

Possible answer: (a) a supervised text classifier (logistic regression on TF-IDF or a fine-tuned small language model): plenty of labelled data and a fixed set of classes; (b) rules or a decision table: the conditions are explicit and decisions must be explainable; (c) a constraint optimisation solver: hard and soft constraints over many variables; (d) an LLM with retrieval over the manual, with citations to the relevant sections and an evaluation set of real questions.

## Summary

- Choose techniques from the problem's shape, the available data and knowledge, and the risks; combine them where useful.
- Learning curves show whether more data will help and how much labelling is needed.
- Weigh operational cost, explainability and failure costs, and use no AI when simpler solutions work.

## Key terms

- **Learning curve:** Performance as a function of training-set size.
- **Technical debt:** Future cost caused by expedient design choices.
- **Gradient-boosted trees:** Strong models for tabular data built from many small trees.
- **Decision table:** A tabular representation of rules and outcomes.
- **Baseline:** The simple reference solution every technique must beat.
