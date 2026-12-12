---
title: "Capstone: a complete delivery pipeline"
kind: capstone
submit: [link, text]
points: 100
minutes: 1200
---

## The brief

Take a real application (yours or an open-source one) with a database and build the delivery system a professional team would want: every change tested and scanned in minutes, signed artifacts, gated environments, progressive delivery with automatic rollback, safe migrations, a secure pipeline and measured delivery performance. Document it so another team could adopt it.

## Requirements

**Continuous integration**

- Lint, format, type checks, unit and integration tests (real database), diff coverage and test reports on pull requests.
- SAST, dependency, secret and IaC/container scanning with sensible gating.
- Pipeline feedback on PRs in under about 10 minutes (show measurements), using caching and parallelism.
- Branch protection with required checks and CODEOWNERS.

**Artifacts and releases**

- One image built per commit, tagged by SHA (and semver on releases), with SBOM, provenance and keyless signature; verified before deployment.
- Automated releases and changelog from conventional commits.

**Delivery**

- Preview environments for pull requests (or a documented alternative).
- Staging and production environments; same digest promoted; smoke tests; production protected.
- A progressive strategy (canary with analysis, blue-green or flag rollout) with automatic or one-command rollback, demonstrated with a broken release.
- Migrations as a dedicated step using expand and contract.
- GitOps or a documented push model with least-privilege credentials.

**Security and operations**

- OIDC instead of stored cloud credentials; pinned actions; least-privilege tokens; no untrusted code with secrets.
- Deployment annotations on a dashboard; DORA metrics calculated from at least two weeks of your pipeline history (or a realistic simulated history, clearly labelled).
- A reusable workflow or template that another service could adopt.

## What to hand in

1. A link to the repository (and deploy repository if separate) with a README: pipeline diagram, how to adopt the template, how to roll back.
2. Evidence: pipeline runs, PR checks, signature verification, the failed canary/rollback, migration steps, DORA calculation.
3. A report (1,000–1,500 words): design choices, security decisions and threats addressed, measured pipeline times, what you'd improve next.

## How it's graded

| Criterion | Points |
| --- | --- |
| CI: tests, scans, speed, branch protection | 20 |
| Artifacts: build once, SBOM, provenance, signing and verification, releases | 15 |
| Delivery: environments, promotion, progressive strategy and rollback | 20 |
| Safe migrations | 10 |
| Pipeline security (OIDC, pinning, permissions, untrusted code) | 15 |
| Operations: annotations, DORA metrics, reusable template | 10 |
| README and report quality | 10 |

## Tips

- Get a minimal end-to-end pipeline (test → build → deploy staging) working in the first week, then add stages.
- Keep secrets out of logs and commits from day one.
- Use fictional data only.
