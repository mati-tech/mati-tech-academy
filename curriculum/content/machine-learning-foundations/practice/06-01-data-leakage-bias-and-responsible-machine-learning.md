---
title: Find the leaks and write a model card
kind: homework
submit: text
points: 20
minutes: 60
---

## Task

**Part A: spot the leaks.** A team built a model to predict, **at the moment a customer signs up**, whether they'll cancel within 3 months. Their features are listed below. For each, say whether it's safe or leaks, and why:

1. Age at sign-up
2. Plan chosen at sign-up
3. Number of support calls in the first 3 months
4. Payment method at sign-up
5. "Cancellation reason" (filled in when a customer cancels)
6. Customer ID (assigned in order of sign-up; the company changed its pricing halfway through the period)
7. Region

**Part B: reproduce leakage.** Repeat the lesson's noise experiment with **your own** settings: 200 examples, 2,000 random features, `k=10` selected features and your own random seed. Report the leaky and honest cross-validated accuracy, and explain the difference in 2–3 sentences.

**Part C: a model card.** Train a model on the breast cancer dataset (any model from this course, in a pipeline, with cross-validation and a final test evaluation). Then write a **model card** (300–500 words) with these sections: intended use (and uses to avoid), data, evaluation (metrics, how measured, and the confusion matrix), limitations and risks, and maintenance. Be honest: this is a small research dataset, not a clinical tool.

## What to hand in

Your answers to Part A, your code and results for Parts B and C, and your model card, as text.

## How it's graded

| Criterion | Points |
| --- | --- |
| Part A: each feature correctly classified with a reason (3 and 5 leak; 6 is a risky proxy) | 6 |
| Part B: experiment reproduced with both numbers and a correct explanation | 4 |
| Part C: model trained with CV and one test evaluation | 3 |
| Model card complete, honest about limitations, intended use and misuse | 7 |
