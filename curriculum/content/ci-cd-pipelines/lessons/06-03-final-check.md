---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Design a complete, secure delivery pipeline for a service
  - Show the course outcomes in a final quiz
skills: [ci-pipelines, continuous-delivery, software-supply-chain-security]
sources:
  - title: "GitHub Actions documentation"
    url: https://docs.github.com/en/actions
  - title: "DORA research"
    url: https://dora.dev/
---

## You've reached the end

You started with "what is CI?". You can now build pipelines that lint, test and scan every change in minutes, produce versioned, signed artifacts with SBOMs, deploy them through environments with rolling, blue-green and canary strategies and safe migrations, keep pipelines secure with OIDC and pinned dependencies, deliver infrastructure through GitOps, verify and roll back deployments, and improve delivery with DORA metrics. The final quiz checks the ideas; the capstone builds it all.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Foundations | Explain CI, continuous delivery and deployment and DORA; write workflows; protect branches |
| 2. Quality | Order tests for fast feedback; run real dependencies; handle flaky tests; scan code, dependencies and secrets; speed up pipelines |
| 3. Artifacts | Build once and version artifacts; publish with SBOMs, signatures and provenance; automate releases |
| 4. Deployment | Promote through environments with gates; choose rolling, blue-green, canary and flags; run expand-and-contract migrations |
| 5. Security and operations | Use OIDC and least privilege; pin actions; avoid pwn requests and injection; GitOps and infra pipelines; verify and roll back |
| 6. Scale | Choose platforms; share templates; scale runners; improve flow by reducing waiting and batch size |

## A reference pipeline

```text
Pull request
  lint · format · types ─┐
  unit tests (sharded) ──┼─► integration tests (service containers) ─► security scans (SAST, deps, secrets, IaC)
  diff coverage ─────────┘                                            ─► preview environment + smoke tests
  required checks + review (CODEOWNERS) ─► merge to main

Main
  build image once (BuildKit cache) ─► SBOM + provenance + cosign signature (OIDC, no stored keys) ─► push by digest
  ─► migrate staging (expand) ─► deploy staging ─► smoke + E2E ─► update GitOps repo
  ─► production: canary 10% → 50% → 100% with automated analysis (errors, latency, conversions)
  ─► annotate dashboards ─► automatic rollback on failed analysis

Ongoing
  Dependabot/Renovate PRs · nightly full E2E and drift detection · DORA metrics per team
```

Check you can explain why each step is there and what would go wrong without it.

## Where to go next

- **Kubernetes Fundamentals** and **Infrastructure as Code** for the platforms you deploy to.
- **Monitoring and Observability** to verify deployments and run SLOs.
- **Software Testing** for stronger automated tests.
- Certifications such as GitHub Actions or GitLab CI/CD certifications if useful for your career.

## Common mistakes to avoid from now on

- Rebuilding per environment; deploying `latest`.
- Long-lived cloud keys in CI; unpinned actions; running untrusted code with secrets.
- Breaking schema changes in one step; no smoke tests or rollback plan.
- Slow, flaky pipelines that teams learn to ignore.

## Try it

Take a project of yours (for example a FastAPI or Flutter backend) and write down its current path to production. Mark each step against the reference pipeline above and pick the three improvements that would help most.

## Summary

- CI gives fast, trusted feedback on small changes; CD makes every change releasable and deployments routine.
- Build once, sign and trace artifacts; promote them through gated environments with safe strategies and migrations.
- Secure the pipeline itself; verify every deployment and roll back fast.
- Measure flow with DORA and keep reducing waiting and batch size.

## Key terms

- **Delivery pipeline:** The automated path from commit to production.
- **Progressive delivery:** Gradual releases with automated checks and rollback.
