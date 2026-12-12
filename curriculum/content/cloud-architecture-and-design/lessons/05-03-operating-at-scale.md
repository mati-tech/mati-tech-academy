---
title: Operating at scale
module: 5
position: 3
minutes: 30
objectives:
  - Manage many accounts and workloads with infrastructure as code and policy
  - Centralise observability, security findings and compliance reporting
  - Build platform capabilities that make the right way the easy way
  - Consider sustainability in operations
skills: [cloud-solution-architecture]
sources:
  - title: "AWS Well-Architected: Operational Excellence pillar"
    url: https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/welcome.html
  - title: "Microsoft Cloud Adoption Framework: Manage"
    url: https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/manage/
  - title: "CNCF: Platforms white paper"
    url: https://tag-app-delivery.cncf.io/whitepapers/platforms/
  - title: "AWS Well-Architected: Sustainability pillar"
    url: https://docs.aws.amazon.com/wellarchitected/latest/sustainability-pillar/sustainability-pillar.html
---

## Why this matters

Ten teams with fifty accounts each doing things their own way means fifty different security setups, unknown costs and incidents nobody can trace. Operating at scale means standardising what should be standard, automating it, and giving teams self-service paths that are secure and compliant by default, without a central team becoming a bottleneck.

## Everything as code

- **Infrastructure as code** (Terraform/OpenTofu, CloudFormation/CDK, Bicep, Pulumi) for accounts, networks, workloads and policies; reviewed in pull requests and applied by pipelines (see the IaC and CI/CD courses).
- **Reusable modules / blueprints** for common patterns ("web service with database", "static site", "data pipeline") with security, logging, backups and tagging built in.
- **Policy as code**: organisation guardrails (lesson 1.2), plus checks in pipelines (Checkov, OPA/Conftest, Sentinel) and admission policies in Kubernetes.

## Central visibility

- **Observability:** metrics, logs and traces from all accounts into central (or federated) platforms, with per-team dashboards and SLOs (see the Monitoring and Observability course).
- **Security posture:** organisation-wide services aggregate findings (AWS Security Hub, Microsoft Defender for Cloud, Google Security Command Center): public buckets, missing MFA, vulnerable images, misconfigurations, scored against benchmarks (CIS, provider foundations).
- **Configuration and compliance:** AWS Config, Azure Policy compliance, Google Cloud Asset Inventory track every resource's configuration history; conformance packs map to standards (ISO 27001, PCI DSS).
- **Cost:** reports and budgets per team, anomaly detection (lesson 5.1).

## Platform engineering

A **platform team** builds an **internal developer platform**: paved roads for common tasks:

- Self-service creation of accounts, environments and services from templates (Backstage software templates, account vending, Terraform modules).
- Golden paths for CI/CD, observability and security that teams get by default.
- Documentation and a service catalogue showing owners, dependencies and runbooks.

The goal: teams deliver independently, while security, reliability and cost standards are met automatically. Treat the platform as a product: talk to its users (developers), measure adoption and satisfaction.

## Operational processes

- Patch and upgrade programmes (OS images, Kubernetes versions, database engine versions before end of support).
- Quota management: request limit increases before they block launches, especially in DR regions.
- Incident management, on-call and postmortems across teams.
- Regular Well-Architected reviews for important workloads.
- Change management that relies on automated checks more than meetings.

## Sustainability

The sixth pillar: reduce the environmental impact of workloads.

- Choose regions with lower carbon intensity where requirements allow (providers publish data and carbon footprint tools).
- Maximise utilisation: right-size, autoscale, scale to zero, use managed and serverless services that share infrastructure.
- Use efficient hardware (ARM processors, newer generations).
- Store and move less data: lifecycle rules, compression, deleting what isn't needed.

Many of these also reduce cost.

## Common mistakes

- **Every team building its own pipeline, network and logging.**
- **A central team approving every change by hand**, becoming the bottleneck.
- **Security findings nobody owns.**
- **Platforms built without asking developers what they need.**

## Try it

1. A company has 30 teams creating cloud resources by hand in a few shared accounts. Describe a two-year improvement plan.
2. What would a "golden path" for a new web service include?

Possible answers: 1. Phase 1: landing zone with accounts per team/environment, central identity and logging, guardrails, tagging policy, cost visibility. Phase 2: Terraform modules and CI/CD templates for common patterns; migrate teams progressively; security posture service with owned findings. Phase 3: an internal developer portal (Backstage) with self-service templates, service catalogue and scorecards; SLOs and Well-Architected reviews for critical services; FinOps reviews. 2. A template that creates the repository, CI/CD pipeline with tests and scans, container platform deployment with autoscaling, managed database with backups, DNS and TLS, dashboards and alerts with SLOs, logging with retention, secrets management, tags and a catalogue entry with the owner and runbook.

## Summary

- Manage everything as code with reusable modules and policy as code.
- Centralise observability, security posture, configuration compliance and cost visibility.
- Platform engineering provides self-service golden paths that make the secure, reliable, cheap way the easy way.
- Run operational processes (patching, quotas, incidents, reviews) and consider sustainability.

## Key terms

- **Internal developer platform:** Self-service tools and paved paths built by a platform team.
- **Golden path:** The supported, recommended way to build and run a type of service.
- **Security posture management:** Continuous assessment of cloud configuration against best practices.
- **Conformance pack:** A set of compliance rules mapped to a standard.
- **Sustainability pillar:** Minimising environmental impact of cloud workloads.
