---
title: Landing zones and account structure
module: 1
position: 2
minutes: 35
objectives:
  - Explain why organisations use many accounts, subscriptions or projects
  - Design an organisation structure with guardrails
  - Centralise identity, logging, security and networking
  - Describe landing zone tools from the major providers
skills: [cloud-solution-architecture]
sources:
  - title: "AWS: Organizing your AWS environment using multiple accounts"
    url: https://docs.aws.amazon.com/whitepapers/latest/organizing-your-aws-environment/organizing-your-aws-environment.html
  - title: "Microsoft Cloud Adoption Framework: Azure landing zones"
    url: https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/
  - title: "Google Cloud: Landing zone design"
    url: https://cloud.google.com/architecture/landing-zones
---

## Why this matters

Many organisations start with one cloud account where developers, test systems and production all live together. Then a test script deletes a production database, nobody can say which team caused a cost spike, and an intern's leaked key exposes everything. A **landing zone** is the well-designed starting environment: separate accounts, central identity and logging, security guardrails and shared networking, ready before workloads move in.

## Why many accounts

The account (AWS), subscription (Azure) or project (Google Cloud) is the strongest **isolation boundary** and the natural unit for:

- **Security blast radius:** a compromise or mistake in one account doesn't reach others.
- **Separation of environments:** production separate from development.
- **Cost:** bills per account show cost per team or product.
- **Quotas and limits:** one team's experiment can't use another's capacity.
- **Permissions:** simpler policies per account.

## A typical structure

```text
Organisation (management account: billing and organisation policies only; no workloads)
├── Security OU
│   ├── log-archive        (central, immutable logs: CloudTrail/Activity Log, config history)
│   └── security-tooling   (GuardDuty/Defender, Security Hub, audit access)
├── Infrastructure OU
│   ├── network            (transit gateway / hub VNet, DNS, egress firewall, VPN/Direct Connect)
│   └── shared-services    (CI/CD runners, artifact registry, monitoring)
├── Workloads OU
│   ├── Prod OU:    shop-prod, payments-prod
│   └── NonProd OU: shop-dev, shop-staging, payments-staging
├── Sandbox OU            (individual experiments, budget limits, auto-cleanup)
└── Suspended OU          (accounts being closed)
```

Azure uses management groups and subscriptions; Google Cloud uses folders and projects. The ideas map directly.

## Guardrails

Policies applied at the organisation or OU level that individual accounts can't override:

- **Preventive:** AWS Service Control Policies, Azure Policy (deny effect), Google Organization Policies. Examples: deny disabling CloudTrail, deny regions you don't use (data residency), deny creating IAM users with access keys, require encryption.
- **Detective:** AWS Config rules, Azure Policy audit, Security Command Center findings: alert when something drifts from the standard.

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Sid": "DenyOutsideApprovedRegions",
    "Effect": "Deny",
    "NotAction": ["iam:*", "organizations:*", "sts:*", "support:*", "cloudfront:*", "route53:*"],
    "Resource": "*",
    "Condition": { "StringNotEquals": { "aws:RequestedRegion": ["eu-central-1", "eu-west-1"] } }
  }]
}
```

(Global services are excluded because they're served from a fixed region.)

## Central services

- **Identity:** one identity provider (Microsoft Entra ID, Google Workspace, Okta) federated to **IAM Identity Center** / Azure RBAC / Google Cloud IAM; people get role-based access to accounts with MFA, no long-lived users per account.
- **Logging:** all audit logs to the log-archive account, write-once (object lock), readable only by security.
- **Security services** enabled organisation-wide with a delegated administrator.
- **Networking:** a hub for shared connectivity, egress inspection and DNS (lesson 4.1).
- **Account vending:** new accounts created from code with the baseline already applied.

## Landing zone tools

- **AWS Control Tower** (and Landing Zone Accelerator, or Account Factory for Terraform).
- **Azure landing zones** (Cloud Adoption Framework; Bicep and Terraform modules).
- **Google Cloud** landing zone blueprints and the Terraform example foundation.

Start with the provider's tool or reference, then adapt. Small organisations can begin with a few accounts (management, logs/security, prod, non-prod) and grow.

## Common mistakes

- **Workloads in the management account.**
- **Everyone with administrator rights everywhere.**
- **Logs stored in the same account an attacker could compromise.**
- **Creating accounts by hand**, each slightly different.

## Try it

1. Design an account structure for a company with two products (a shop and a payments API), dev/staging/prod environments, and a small security team.
2. Write in words two guardrails you'd apply to all production accounts.

Possible answers: 1. Management account (billing, policies); Security OU with log-archive and security-tooling; Infrastructure OU with network and shared-services; Workloads OU with Prod (shop-prod, payments-prod) and NonProd (shop-dev, shop-staging, payments-dev, payments-staging); Sandbox OU. Identity via Identity Center with roles per team and account. 2. Deny actions that disable or delete audit logging and security services; deny use of regions outside the approved ones; (also: require encryption for storage, deny public S3 buckets, deny IAM users with long-lived keys).

## Summary

- Accounts/subscriptions/projects are the strongest isolation unit for security, environments, cost and quotas.
- A landing zone organises them into OUs with central identity, logging, security and networking.
- Guardrails (preventive and detective policies) enforce standards organisation-wide.
- Use provider landing-zone tools and vend accounts from code.

## Key terms

- **Landing zone:** A pre-configured, secure multi-account cloud environment.
- **Organisational unit (OU):** A group of accounts sharing policies.
- **Guardrail:** A policy that prevents or detects non-compliant changes.
- **Service Control Policy:** An AWS organisation policy limiting permissions in accounts.
- **Account vending:** Automated creation of accounts with a baseline.
