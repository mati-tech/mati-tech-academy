---
title: Harden a pipeline
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

Audit and harden the pipelines in your repository:

1. Run `zizmor` (or a similar workflow auditor) and OpenSSF Scorecard; list the findings.
2. Set default token permissions to read-only and grant extra permissions per job.
3. Pin every third-party action to a full commit SHA with a version comment, and configure Dependabot or Renovate to update them.
4. Replace any long-lived cloud or registry secret with OIDC (cloud role restricted to your repository and environment), or explain how you would if you have no cloud account.
5. Find or create an example of script injection (an untrusted value in a `run:` step) and fix it with an environment variable.
6. Add CODEOWNERS so changes to `.github/workflows/` require review by you, and enable secret push protection.
7. Run the auditors again and compare.

## What to hand in

A link to the repository and a text answer with before/after findings, the OIDC trust policy (or design), and your injection example and fix.

## How it's graded

| Criterion | Points |
| --- | --- |
| Audit run and findings understood | 3 |
| Least-privilege permissions | 3 |
| Actions pinned and kept updated | 4 |
| OIDC replacing stored credentials | 5 |
| Injection fixed; CODEOWNERS and push protection | 3 |
| Before/after comparison | 2 |
