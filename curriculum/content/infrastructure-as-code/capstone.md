---
title: "Capstone: a production-style environment as code"
kind: capstone
submit: [link, text]
points: 100
minutes: 1200
---

## The brief

Build, from code only, a complete environment for a small web application (yours, or a sample app such as a simple API with a database) in two environments, dev and prod, delivered through a pipeline. Someone else should be able to clone your repository and rebuild everything from the README.

## Requirements

**Provisioning (Terraform or OpenTofu)**

- Network across at least two availability zones with public and private subnets.
- Application servers (or containers on a managed service) behind a load balancer, with no open SSH.
- A managed database in private subnets: encrypted, backups enabled, deletion protection and `prevent_destroy`, password managed by the cloud's secret service.
- At least two reusable, versioned modules of your own with typed inputs, outputs, README and `terraform test` tests.
- Separate remote, locked state per environment and layer; environments differ only in inputs.
- Everything tagged with environment, owner and `managed_by`.

**Configuration (Ansible and/or images)**

- Servers configured by an Ansible role (idempotent second run), or images baked with Packer running Ansible.
- No secrets in Git, images or plain-text variables.

**Delivery**

- Pull requests run fmt, validate, lint, a security scan, tests and plans for both environments, with the plan visible.
- OIDC authentication; read-only role for plans, separate write role for apply.
- Apply from `main` only, with approval for prod.
- Nightly drift detection.

**Operations**

- A runbook: how to deploy a change, roll back, rotate the database password, and recover from a failed apply.
- One demonstrated refactor using `moved` blocks and one import of a resource created by hand.

## What to hand in

1. A link to the repository with a README (architecture diagram, setup steps, costs).
2. Links to pipeline runs: a failed check, a successful plan and apply to dev and prod, and a drift detection.
3. A written report (1,000–1,500 words): design decisions, security choices, what went wrong and how you fixed it, estimated monthly costs and how you'd reduce them, and what you'd add next.
4. Confirmation (a screenshot or command output) that you destroyed the environments afterwards, if they were for learning only.

## How it's graded

| Criterion | Points |
| --- | --- |
| Network, compute and database correct, secure and highly available | 20 |
| Module quality, versioning and tests | 15 |
| State, environments and layering | 10 |
| Configuration management or image pipeline, idempotent | 10 |
| Secrets and credentials handled safely (OIDC, no secrets in code) | 10 |
| CI/CD with checks, plan review, approvals and drift detection | 15 |
| Import and moved-block refactor demonstrated | 5 |
| README, runbook and report | 15 |

## Tips

- Start with dev and the pipeline early; add prod when dev is stable.
- Keep a cost alert on, and destroy dev overnight if you don't need it.
- Commit small changes with meaningful messages; your history is part of the portfolio.
