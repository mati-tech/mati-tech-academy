---
title: Set up CI for a project
kind: homework
submit: [link, text]
points: 15
minutes: 90
---

## Task

Use a small project of your own (any language) with at least five automated tests, in a GitHub repository (GitLab is fine too).

1. Add a workflow that runs on every push to `main` and every pull request: lint/format check and tests, as separate parallel jobs, with least-privilege `permissions` and `concurrency` to cancel outdated runs.
2. Add a matrix for at least two language versions you support.
3. Protect `main`: require a pull request, one approval (a friend or classmate) and your CI checks.
4. Open a pull request that breaks a test; show that it can't be merged. Fix it and merge.
5. Add pre-commit hooks for the same lint/format checks.

## What to hand in

A link to the repository and the two pull requests, and a text answer with a screenshot of the branch protection settings and one paragraph on what you'd add next.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct triggers, parallel jobs, permissions and concurrency | 5 |
| Working matrix | 3 |
| Branch protection with required checks demonstrated | 4 |
| Pre-commit hooks | 2 |
| Clear reflection | 1 |
