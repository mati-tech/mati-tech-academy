---
title: "Case study: routing support tickets"
module: 6
position: 1
minutes: 45
objectives:
  - Design an NLP solution for a business problem
  - Compare approaches on real constraints
  - Deploy and monitor a text model
skills: [nlp-models, nlp-applications]
sources:
  - title: "Google: Machine learning guide to text classification"
    url: https://developers.google.com/machine-learning/guides/text-classification
  - title: "scikit-learn: Probability calibration"
    url: https://scikit-learn.org/stable/modules/calibration.html
  - title: "Anthropic: Prompt engineering overview"
    url: https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/overview
---

## Why this matters

Real NLP projects aren't about the best model on a leaderboard; they're about solving a business problem within constraints of data, cost, latency, languages and risk. This case study follows an online marketplace that receives 6,000 support messages a day in Russian, Uzbek and English, and wants them routed to the right team automatically, so customers wait less and agents spend less time triaging.

## Requirements

- Five queues: billing, delivery, returns, technical, account. Misroutes cost about 10 minutes of agent time each; unrouted tickets go to a triage team.
- Latency under 1 second; must work in three languages; personal data must stay inside the company's cloud region.
- Success: at least 80% of tickets routed automatically with at least 95% routing accuracy among them.

## Options compared

| Approach | Pros | Cons |
|---|---|---|
| Keyword rules | Transparent, no training data | Brittle, poor recall, three languages of rules |
| TF-IDF + logistic regression | Cheap, fast, explainable, strong baseline | Weak on paraphrases, separate vocabulary per language |
| Fine-tuned multilingual encoder | Handles paraphrase and languages; fast on CPU when small | Needs labelled data and ML infrastructure |
| LLM with a prompt | No training, handles anything | Per-token cost at 6,000/day, latency, data residency, needs evaluation |

The team labelled 4,000 historical tickets (two annotators, kappa 0.81 after guideline revisions), then evaluated candidates on a held-out month.

## Routing with a confidence threshold

The key design choice is the **threshold**: route automatically only when the model is confident; send the rest to triage. The example simulates model confidence scores where higher confidence means more often correct, and finds the threshold that meets the target:

```python
import numpy as np
rng = np.random.default_rng(80)
n = 6000
conf = rng.beta(5, 1.6, n)                                         # model's top-class probability per ticket
correct = rng.random(n) < (0.35 + 0.63 * conf)                     # more confident -> more often right
print(f"routing everything: accuracy {correct.mean():.1%}")
print(f"{'threshold':>9} {'auto-routed':>12} {'accuracy (auto)':>16} {'misroutes/day':>14} {'to triage/day':>14}")
best = None
for t in [0.5, 0.6, 0.7, 0.75, 0.8, 0.85, 0.9]:
    auto = conf >= t; acc = correct[auto].mean()
    print(f"{t:9.2f} {auto.mean():12.0%} {acc:16.1%} {int((~correct[auto]).sum()):14d} {int((~auto).sum()):14d}")
    if acc >= 0.95 and auto.mean() >= 0.8 and best is None: best = t
print("threshold meeting both targets:", best if best is not None else "none: improve the model or relax a target")
```

```text
routing everything: accuracy 82.8%
threshold  auto-routed  accuracy (auto)  misroutes/day  to triage/day
     0.50          93%            84.3%            871            444
     0.60          83%            86.0%            697           1016
     0.70          68%            88.5%            470           1920
     0.75          58%            89.6%            363           2521
     0.80          46%            91.2%            243           3237
     0.85          33%            92.8%            142           4025
     0.90          20%            93.9%             72           4824
threshold meeting both targets: none: improve the model or relax a target
```

Routing everything gives poor accuracy; raising the threshold trades coverage for accuracy. In this run, no single threshold reaches both 80% automatic coverage and 95% accuracy: the model isn't good enough yet. That's a useful result, not a failure: the options are to improve the model (more labelled data for confused queues, a fine-tuned encoder instead of TF-IDF), relax a target with the business (90% accuracy may already save more time than it costs), or route by queue with different thresholds. Probability calibration (lesson 2.2) makes the thresholds trustworthy.

## The outcome

The team chose a fine-tuned small multilingual encoder (exported to ONNX, about 15 ms on CPU), with per-queue thresholds; an LLM fallback for the long tail was considered but rejected on cost and data residency grounds. After a shadow month and a canary, 83% of tickets are auto-routed at 96% accuracy. Monitoring tracks volume and confidence per language, the share sent to triage, agent corrections (used as new labels) and drift when new products launch. A monthly retraining adds corrected tickets.

## Common mistakes

- **Optimising accuracy on all tickets** instead of the business trade-off.
- **No threshold or fallback** for uncertain predictions.
- **Ignoring languages** that are a minority of the data.
- **Choosing an LLM** without checking cost, latency and data rules.
- **No feedback loop** from agent corrections.

## Try it

After a new "subscriptions" product launches, auto-routing accuracy drops to 88%. What does your monitoring show and what do you do?

Possible answer: monitoring would show more low-confidence tickets, more agent corrections and new frequent words ("subscription", "renewal") misrouted between billing and account. Short term: raise thresholds so uncertain tickets go to triage; add rules for clear new keywords. Then: decide whether "subscriptions" needs its own queue, label new tickets (agent corrections help), retrain, evaluate on recent data, and roll out via shadow/canary again.

## Summary

- Start from business requirements: costs of errors, languages, latency, data rules and success targets.
- Compare rules, classic models, fine-tuned encoders and LLMs on real constraints, not only accuracy.
- Confidence thresholds trade coverage for accuracy; deploy with fallbacks, monitoring and feedback loops.

## Key terms

- **Coverage:** The share of items handled automatically.
- **Confidence threshold:** The minimum model confidence for automatic action.
- **Fallback:** What happens to items the model doesn't handle.
- **Data residency:** Rules about where data may be stored or processed.
- **Human-in-the-loop:** People reviewing or correcting model decisions.
