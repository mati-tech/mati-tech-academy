---
title: Bayes in the real world
kind: homework
submit: text
points: 15
minutes: 75
---

## Task

1. A screening test for a condition affecting 0.5% of people has 95% sensitivity and 97% specificity.
   - Compute P(condition | positive) and P(no condition | negative) with Bayes' theorem.
   - Check both with a simulation of at least one million people.
   - A second, independent test is positive too. Update the probability.
2. An email filter: 40% of emails are spam. The word "free" appears in 30% of spam and 5% of other emails; "meeting" appears in 2% of spam and 20% of other emails. Assuming independence (Naive Bayes), compute P(spam | contains "free" and not "meeting").
3. Find a real example (news, health, security alerts, fraud) where ignoring the base rate could lead to a wrong decision. Explain it in one paragraph with rough numbers.

## What to hand in

Calculations, code and output, and your paragraph.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct posterior probabilities for the test | 4 |
| Simulation that confirms them | 3 |
| Correct second-test update | 2 |
| Correct Naive Bayes calculation | 3 |
| Clear real-world base-rate example | 3 |
