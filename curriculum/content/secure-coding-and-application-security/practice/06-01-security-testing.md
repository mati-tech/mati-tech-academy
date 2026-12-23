---
title: Build a security pipeline
kind: homework
submit: [link, text]
points: 20
minutes: 300
---

## Task

For a repository you control, add a security pipeline (GitHub Actions, GitLab CI or similar):

1. Secret scanning (Gitleaks) and dependency scanning (pip-audit, npm audit or OSV-Scanner).
2. SAST (Semgrep or Bandit/CodeQL) with a baseline so only new findings fail the build; write one custom rule for a dangerous pattern in your codebase.
3. Container or IaC scanning (Trivy or Checkov) if the project has a Dockerfile or infrastructure code.
4. A DAST baseline scan (OWASP ZAP) against a locally started instance in CI, with authentication if possible.
5. Pin actions by commit SHA, use least-privilege tokens, and document how findings are triaged with SLAs.

## What to hand in

A link to the repository with the pipeline and a passing run, and a text answer with findings triaged and your SLA policy.

## How it's graded

| Criterion | Points |
| --- | --- |
| Secret and dependency scanning | 4 |
| SAST with baseline and custom rule | 5 |
| Container/IaC scanning | 3 |
| DAST in CI | 4 |
| Pipeline hardening and triage policy | 4 |
