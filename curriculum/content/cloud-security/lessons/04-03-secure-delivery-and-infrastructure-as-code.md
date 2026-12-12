---
title: Secure delivery and infrastructure as code
module: 4
position: 3
minutes: 30
objectives:
  - Scan infrastructure as code and images before deployment
  - Enforce security policy in pipelines and at deployment time
  - Secure CI/CD credentials and the software supply chain
skills: [cloud-security-posture, cloud-identity-security]
sources:
  - title: "Checkov documentation"
    url: https://www.checkov.io/
  - title: "OWASP Top 10 CI/CD Security Risks"
    url: https://owasp.org/www-project-top-10-ci-cd-security-risks/
  - title: "SLSA framework"
    url: https://slsa.dev/
---

## Why this matters

In a cloud organisation most infrastructure is created by code and pipelines. That's an opportunity: if security checks run on every change, misconfigurations are caught **before** they exist, at a fraction of the cost of finding them in production. It's also a risk: whoever controls the pipeline controls the cloud.

## Shift left: checks before deployment

| Check | Tools | Catches |
| --- | --- | --- |
| IaC scanning | Checkov, Trivy config, KICS, tfsec rules in Trivy | Public buckets, open security groups, missing encryption, wildcard IAM |
| Policy as code | OPA/Conftest, Sentinel, Checkov custom policies | Organisation rules: approved regions, mandatory tags, instance types |
| Secrets scanning | Gitleaks, TruffleHog, platform push protection | Keys and passwords in code |
| Dependency and image scanning | Trivy, Grype, Dependabot | Known vulnerabilities |
| SAST | CodeQL, Semgrep | Injection, unsafe code patterns |
| Terraform plan review | Plan output in the PR | Unexpected destroys or permission changes |

```bash
checkov -d infra/ --framework terraform --quiet
trivy config infra/
conftest test plan.json --policy policy/
```

Gate on new high-severity findings; document accepted risks with suppressions and reasons; feed results to developers in the pull request, where fixing is cheapest.

## Enforce at deployment time too

Pipelines can be bypassed (manual changes, other tools), so back them with:

- **Organisation guardrails** (SCPs, Azure Policy deny, Organization Policies).
- **Admission control** in Kubernetes (Kyverno/Gatekeeper; signed images only).
- **Detective rules** and CSPM for anything that slips through (module 1).

## Securing the pipeline itself

The CI/CD system is a high-value target (see the OWASP Top 10 CI/CD Security Risks):

- **No long-lived cloud credentials:** OIDC federation with roles restricted to repository, branch and environment.
- **Separate roles:** read-only for plans and tests; write only for applying from the main branch after review; production deployments gated by environment protections.
- **Protect the code that controls deployments:** branch protection, required reviews, CODEOWNERS for workflow and IaC files.
- **Third-party actions and dependencies** pinned to commit SHAs and reviewed; no untrusted pull request code with secrets.
- **Self-hosted runners** ephemeral and isolated.
- **Artifact integrity:** SBOMs, signatures and provenance (SLSA) verified before deployment.
- **Audit:** who changed pipelines, secrets and environment settings.

## A secure delivery flow

```text
PR: lint · tests · SAST · secrets scan · IaC scan · policy checks · terraform plan (read-only role) → review
merge: build image → scan → SBOM + sign → deploy to staging (OIDC role) → tests
approve: apply/deploy to production (protected environment, write role) → verify signature at admission
continuous: CSPM + runtime detection + drift detection
```

## Common mistakes

- **Scanners that only report**, never blocking anything.
- **Pipelines with administrator credentials** stored as secrets.
- **Manual console changes** bypassing all checks.
- **Security checks run only before releases**, too late and too slow.

## Try it

1. Checkov flags 40 issues in an existing Terraform repository. How do you introduce it without stopping all work?
2. Why should Terraform plans run with a read-only role and applies with a separate write role?

Possible answers: 1. Run in report mode to establish a baseline; fail the pipeline only for new high/critical findings (or on changed files); fix existing critical issues first with owners and dates; suppress accepted ones in code with reasons; add organisation guardrails for the most important rules. 2. Plans run on every pull request, including branches anyone can push; a read-only role limits damage if a malicious or mistaken PR tries to change infrastructure. The write role is available only to the reviewed apply on the main branch in a protected environment.

## Summary

- Shift security left: IaC, policy, secrets, dependency, image and code scanning in pull requests, with sensible gating.
- Back pipeline checks with organisation guardrails, admission control and CSPM.
- Secure the pipeline: OIDC, split roles, protected branches and environments, pinned dependencies, isolated runners, signed artifacts and audit logs.

## Key terms

- **Shift left:** Moving security checks earlier in development.
- **IaC scanning:** Static analysis of infrastructure code for misconfigurations.
- **Policy as code:** Security rules written as code and enforced automatically.
- **Admission control:** Validating resources when they're created in a platform.
- **Software supply chain:** Everything that builds and delivers software.
