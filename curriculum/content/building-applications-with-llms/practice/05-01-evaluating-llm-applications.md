---
title: Evaluate and red-team an assistant
kind: homework
submit: [link, text]
points: 20
minutes: 180
---

## Task

Take one of your earlier assistants.

1. Build an evaluation set of at least 40 cases: normal requests, edge cases, out-of-scope questions, and at least 8 prompt-injection attempts (direct and hidden inside documents or tool results).
2. Score with code checks where possible and a model grader with a written rubric for one subjective quality; check the grader against your own labels on 10 cases.
3. Run the suite as a script that exits with a failure code below a threshold, and add it to CI (GitHub Actions).
4. Fix the two most important failures (prompt, retrieval, tools or guardrails) and rerun.
5. Map your defences to at least five OWASP Top 10 for LLM risks.

## What to hand in

A link to the repository with the eval suite and CI run, and a text answer with results before and after, grader agreement, and the OWASP mapping.

## How it's graded

| Criterion | Points |
| --- | --- |
| Varied evaluation set with injection cases | 5 |
| Sensible scoring and grader calibration | 5 |
| Eval running in CI with a threshold | 4 |
| Measured fixes | 3 |
| OWASP mapping | 3 |
