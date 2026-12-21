---
title: Least-privilege cloud policies
kind: homework
submit: [link, text]
points: 15
minutes: 120
---

## Task

An online shop runs on AWS (or Azure or GCP if you prefer; adapt the terms). It has: a web app that reads product images from one bucket and writes order PDFs to another; a nightly job that reads the orders database snapshot bucket; developers who deploy through CI; and an auditor who needs read-only access to logs.

1. Write a policy (JSON) for each identity with only the permissions it needs.
2. Add one organisation-level guardrail (for example, deny disabling CloudTrail or deny public buckets).
3. Test at least two policies with the IAM Policy Simulator or by reasoning through the evaluation logic, including one request that must be denied.
4. Explain which identities should use roles with temporary credentials and how CI should authenticate.

## What to hand in

A link to the policy files and a text answer with test results and explanations.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct, least-privilege policies | 6 |
| Guardrail | 3 |
| Tests including a denial | 3 |
| Temporary credentials and CI design | 3 |
