---
title: "Capstone: deploy a production-style application to the cloud"
kind: capstone
submit: [link, text]
points: 100
minutes: 900
---

## The brief

Deploy a small web application with a database to a public cloud the way a professional team would: secure, reliable, monitored, automated and with known costs. Then document it so another engineer could run it. Use free tiers or credits where possible, set a budget alert first, and tear the environment down when you're done (keep the code and evidence).

## The application

Any web app or API you wrote (for example from the Docker or Python courses) that uses a relational database and stores at least one kind of file (uploads, exports or images). It needs a `/health` endpoint.

## Requirements

1. **Account and access:** root MFA, an admin identity via SSO or a separate user with MFA, budget alerts, audit logging; the app uses a role (no access keys); CI/CD (if used) uses OIDC.
2. **Network:** a VPC with public and private subnets in two AZs; only the load balancer or CDN is public; security groups reference each other; admin access via a session manager (no open SSH).
3. **Compute:** the app runs on a managed container service, VMs in an auto scaling group, or a PaaS, behind a load balancer with health checks; at least two instances in two AZs (or the platform's equivalent).
4. **Data:** a managed database in private subnets with automated backups; files in a private bucket with versioning; secrets in a secrets manager.
5. **Edge:** your own domain or the provider's domain with HTTPS via a managed certificate; optional CDN for static files.
6. **Operations:** infrastructure defined in IaC (Terraform/OpenTofu, CloudFormation, Bicep or Pulumi) in a repository; a dashboard with the golden signals; at least three meaningful alerts; log retention set.
7. **Recovery:** stated RPO and RTO; a **tested** restore of the database to a new instance, with the time it took.
8. **Cost:** a monthly cost estimate from the calculator, actual spend during the project, and tags on all resources.

## What to hand in

1. A link to the repository with application code, IaC and a README (architecture diagram, how to deploy and destroy, configuration, runbook for the restore).
2. A report of 5–8 pages: architecture and decisions (at least three ADRs), security measures, evidence (screenshots with account details removed), the restore test results, costs, and a reflection on what you'd improve for a real production launch.

## How it's graded

| Criterion | Points |
| --- | --- |
| Secure account and least-privilege access (roles, no keys, MFA) | 15 |
| Network design: private tiers, minimal exposure, session manager | 15 |
| Reliable compute across two AZs with health checks | 15 |
| Data: private managed database, backups, versioned bucket, secrets manager | 15 |
| Infrastructure as code that can recreate the environment | 15 |
| Monitoring, alerts and a tested restore with RPO/RTO | 15 |
| Cost estimate, tags and report quality | 10 |
