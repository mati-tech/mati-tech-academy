---
title: Strengthen tests with properties and mutants
kind: homework
submit: [link, text]
points: 15
minutes: 180
---

## Task

1. Choose a module with business logic (pricing, validation, parsing) and its existing tests.
2. Run a mutation testing tool (mutmut, cosmic-ray, PIT or Stryker) and record the score and surviving mutants.
3. Add tests, including at least two property-based tests with Hypothesis (or the equivalent in your language), to kill the meaningful survivors.
4. Rerun and report the new score, explaining any equivalent mutants.

## What to hand in

A repository link, and a text answer with before and after scores and your analysis.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct mutation run | 3 |
| Analysis of survivors | 4 |
| Property-based tests | 4 |
| Improved score and explanation | 4 |
