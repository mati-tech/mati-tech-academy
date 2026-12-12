---
title: An infrastructure pipeline
kind: homework
submit: [link, text]
points: 25
minutes: 180
---

## Task

Add a pipeline (GitHub Actions, GitLab CI or similar) to the repository from an earlier task.

1. On every pull request: `terraform fmt -check`, `validate`, TFLint, a security scanner (Checkov or Trivy), `terraform test`, and a plan for at least one environment. Post the plan as a PR comment or job summary.
2. Authenticate to the cloud with OIDC and a read-only role for plans (or, if you're using the local provider only, explain in writing how you would set this up).
3. On merge to `main`: apply the **saved** plan, in a job protected by an environment with a required reviewer and a concurrency group.
4. Add a scheduled workflow that runs `terraform plan -detailed-exitcode` nightly and fails (or opens an issue) when drift is found.
5. Demonstrate: open a PR that breaks formatting (pipeline fails), one that introduces an insecure setting (scanner fails), and one valid change that is planned, approved and applied. Then make a manual change in the console and show the drift job detecting it.

## What to hand in

A link to your repository and the pull requests, and a text answer with links to the failed and successful runs, the drift-detection run, and a diagram or list of the roles and approvals involved.

## How it's graded

| Criterion | Points |
| --- | --- |
| PR checks: fmt, validate, lint, scan, test, plan | 7 |
| Plan visible to reviewers | 3 |
| OIDC with separate plan and apply permissions (or a sound written design) | 4 |
| Apply of saved plan with approval and concurrency | 5 |
| Drift detection working and demonstrated | 4 |
| Demonstration PRs | 2 |
