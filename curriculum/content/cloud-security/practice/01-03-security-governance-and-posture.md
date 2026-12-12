---
title: Assess and baseline a cloud account
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

Use a personal lab account (free tier) that you own. Never scan accounts you don't own.

1. Run Prowler (or ScoutSuite / your provider's CSPM) against the account with a CIS benchmark profile; save the report.
2. List the findings by severity and pick the ten most important, explaining your prioritisation (exposure, exploitability, impact).
3. Fix at least six of them, preferably with infrastructure as code, and re-run the scan.
4. Apply at least two preventive guardrails (SCPs if you use AWS Organizations, Azure Policy deny assignments, or Google organisation policies), and show a blocked action.
5. Enable audit logging in all regions to a protected bucket and managed threat detection.
6. Write a one-page baseline for a small organisation based on what you learned.

## What to hand in

A link to your IaC or configuration and a text answer with before/after scan summaries, your prioritisation, guardrail evidence and the baseline document.

## How it's graded

| Criterion | Points |
| --- | --- |
| Scan run and findings understood | 3 |
| Sound prioritisation | 4 |
| Findings fixed (IaC preferred), verified by rescan | 5 |
| Working preventive guardrails | 4 |
| Logging, threat detection and baseline document | 4 |
