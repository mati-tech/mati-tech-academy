---
title: Security governance and posture
module: 1
position: 3
minutes: 30
objectives:
  - Use frameworks and benchmarks to define a cloud security baseline
  - Enforce the baseline with guardrails and policy as code
  - Measure posture with CSPM and open-source scanners
skills: [cloud-security-posture]
sources:
  - title: "CIS Amazon Web Services Foundations Benchmark"
    url: https://www.cisecurity.org/benchmark/amazon_web_services
  - title: "Prowler documentation"
    url: https://docs.prowler.com/
  - title: "AWS Security Hub: Foundational Security Best Practices"
    url: https://docs.aws.amazon.com/securityhub/latest/userguide/fsbp-standard.html
---

## Why this matters

Without an agreed baseline, every team decides its own security level, and the weakest account becomes the entry point. Governance defines **what good looks like**, guardrails **enforce** it automatically, and posture management **measures** how far you are from it, continuously, across every account.

## Frameworks and benchmarks

- **Provider frameworks:** AWS Security Reference Architecture and Foundational Security Best Practices, Microsoft cloud security benchmark, Google Cloud security foundations blueprint.
- **CIS Benchmarks:** concrete, testable settings for AWS, Azure, Google Cloud, Kubernetes and operating systems (for example "ensure MFA is enabled for the root user", "ensure CloudTrail is enabled in all regions").
- **Cloud Security Alliance** Cloud Controls Matrix: controls mapped to many standards.
- **NIST CSF**, **ISO 27001/27017**: organisational frameworks (module 6).

Pick a benchmark as your starting baseline, adapt it, and document exceptions.

## A minimal baseline for any cloud organisation

1. Root/owner accounts: MFA (hardware key), no access keys, used only for break-glass.
2. Central identity with MFA; no long-lived user access keys.
3. Audit logging enabled in all accounts and regions, sent to a protected central archive.
4. Threat detection enabled organisation-wide (GuardDuty, Defender for Cloud, Security Command Center).
5. Block public access to storage at the organisation/account level.
6. Encryption at rest by default; TLS enforced.
7. Default security groups closing all traffic; no `0.0.0.0/0` on admin ports.
8. Budgets and cost anomaly alerts (attacks often show up as cost).
9. Region restrictions for unused regions.
10. Backups with immutability for critical data.

## Enforce: guardrails and policy as code

- **Preventive:** Service Control Policies, Azure Policy deny, Organization Policies (for example deny disabling CloudTrail, deny public buckets, require IMDSv2).
- **Detective:** AWS Config rules, Azure Policy audit, Security Command Center findings.
- **In pipelines:** Checkov, Trivy, OPA/Conftest checks on Terraform and Kubernetes before deployment (module 4).
- **Auto-remediation** for safe cases (for example re-enable block public access), with notifications.

## Measure: posture management

**CSPM** (cloud security posture management) continuously scans configurations against benchmarks and reports findings with severity:

- Native: AWS Security Hub, Microsoft Defender for Cloud (secure score), Google Security Command Center.
- Open source: **Prowler** (AWS, Azure, Google Cloud, Kubernetes), ScoutSuite, Steampipe compliance mods.
- Commercial **CNAPP** platforms (Wiz, Prisma Cloud, Orca, and others) combine posture, workload vulnerabilities, identities and attack-path analysis.

```bash
pip install prowler
prowler aws --compliance cis_3.0_aws --output-formats html,csv
prowler azure --az-cli-auth --severity critical high
```

## Running it as a programme

- **Ownership:** every account and finding has an owner team.
- **Prioritise** by severity **and** exposure: a public, internet-facing resource with sensitive data first. Attack-path analysis helps (which findings combine into a real path to crown jewels).
- **Service levels:** for example critical within 7 days, high within 30.
- **Track trends:** posture score by team, open criticals, time to remediate.
- **Exceptions** documented with an expiry and compensating controls.

## Common mistakes

- **Thousands of findings with no owners**, so nothing gets fixed.
- **Only detective controls**, so the same misconfiguration keeps reappearing.
- **Treating the posture score as the goal** rather than real risk reduction.
- **Exceptions that never expire.**

## Try it

1. Write three preventive guardrails you'd apply to every account, in words.
2. A CSPM report shows 1,200 findings. How do you decide what to fix first?

Possible answers: 1. Deny stopping or deleting audit logging and threat detection; deny making storage public (enforce block public access); deny launching instances without IMDSv2 (also: deny unused regions, deny creating IAM user access keys). 2. Filter by severity and exposure: internet-facing resources, admin access without MFA, public data stores, and identities with paths to sensitive data first; group findings by root cause (one template causing hundreds) and fix at the source; assign owners and deadlines; add preventive guardrails so they don't return.

## Summary

- Use provider frameworks and CIS benchmarks to define a baseline; start with a minimal set of high-value controls.
- Enforce with preventive guardrails, detective rules, pipeline checks and safe auto-remediation.
- Measure posture continuously with CSPM tools; prioritise by severity and exposure; assign owners, deadlines and expiring exceptions.

## Key terms

- **Baseline:** The minimum security configuration required everywhere.
- **CIS Benchmark:** Consensus-based secure configuration guidelines.
- **CSPM:** Cloud security posture management.
- **CNAPP:** Cloud-native application protection platform combining posture, workload and identity security.
- **Auto-remediation:** Automatically fixing certain findings.
