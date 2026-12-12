---
title: Secure the delivery pipeline
kind: homework
submit: [link, text]
points: 20
minutes: 150
---

## Task

Take a small Terraform project (yours or a sample) with a container image:

1. Add Checkov (or Trivy config) and a secrets scanner to the pull request pipeline; introduce three deliberate misconfigurations (public bucket, open SSH, wildcard IAM) and a fake secret, and show the pipeline catching them.
2. Write one custom policy (OPA/Conftest or Checkov custom check) enforcing an organisation rule, for example "all buckets must have a `data_class` tag" or "only approved regions".
3. Scan the container image with Trivy and block critical, fixable vulnerabilities; fix them by updating the base image.
4. Configure OIDC from the pipeline to the cloud with separate plan (read-only) and apply (write) roles, restricted to the main branch and a protected environment.
5. Pin all third-party actions to commit SHAs and enable automated updates.

## What to hand in

A link to the repository with failing and passing pipeline runs, and a text answer explaining each control and the threat it addresses.

## How it's graded

| Criterion | Points |
| --- | --- |
| IaC and secrets scanning catching the planted issues | 5 |
| Custom policy working | 4 |
| Image scanning with gating and fix | 4 |
| OIDC with split, restricted roles | 5 |
| Pinned actions and updates | 2 |
