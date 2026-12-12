---
title: Environments and promotion
module: 4
position: 1
minutes: 30
objectives:
  - Deploy one artifact through dev, staging and production with gates
  - Use deployment environments with protection rules and scoped secrets
  - Manage configuration per environment and preview environments for pull requests
skills: [continuous-delivery]
sources:
  - title: "GitHub Docs: Managing environments for deployment"
    url: https://docs.github.com/en/actions/managing-workflow-runs-and-deployments/managing-deployments/managing-environments-for-deployment
  - title: "GitLab Docs: Environments and deployments"
    url: https://docs.gitlab.com/ci/environments/
  - title: "The Twelve-Factor App: Config"
    url: https://12factor.net/config
---

## Why this matters

Testing only on a developer's laptop and then deploying to production is a gamble. Environments that resemble production catch problems early, and **gates** between them (tests, approvals, health checks) stop bad changes from reaching users, without slowing good ones down.

## Typical environments

| Environment | Purpose | Deployed |
| --- | --- | --- |
| **Preview** (per pull request) | Review a change running, share with designers or product owners | On each PR, deleted when closed |
| **Dev / integration** | Latest main for developers | Every merge |
| **Staging / pre-production** | Production-like final check: real infrastructure shape, migrations, E2E and smoke tests | Every merge or release candidate |
| **Production** | Real users | After gates pass (automatically or with approval) |

Keep staging **as close to production as you can afford**: same deployment method, same infrastructure code, similar data shape (never real personal data unless properly anonymised).

## A promotion pipeline

```yaml
name: deliver
on:
  push:
    branches: [main]

permissions:
  contents: read
  packages: write
  id-token: write

jobs:
  build:
    runs-on: ubuntu-latest
    outputs:
      image: ${{ steps.out.outputs.image }}
    steps:
      - uses: actions/checkout@v4
      - uses: docker/login-action@v3
        with: { registry: ghcr.io, username: "${{ github.actor }}", password: "${{ secrets.GITHUB_TOKEN }}" }
      - uses: docker/build-push-action@v6
        id: build
        with: { context: ., push: true, tags: "ghcr.io/mati-tech/shop-api:${{ github.sha }}" }
      - id: out
        run: echo "image=ghcr.io/mati-tech/shop-api@${{ steps.build.outputs.digest }}" >> "$GITHUB_OUTPUT"

  deploy-staging:
    needs: build
    runs-on: ubuntu-latest
    environment: staging
    steps:
      - run: ./deploy.sh staging "${{ needs.build.outputs.image }}"
      - run: ./smoke-test.sh https://staging.shop.example.com

  deploy-production:
    needs: [build, deploy-staging]
    runs-on: ubuntu-latest
    environment:
      name: production
      url: https://shop.example.com
    steps:
      - run: ./deploy.sh production "${{ needs.build.outputs.image }}"
      - run: ./smoke-test.sh https://shop.example.com
```

The **same image digest** goes to both environments; only configuration differs.

## Environments as gates

In GitHub (Settings → Environments) or GitLab, each environment can have:

- **Required reviewers** (approval before the job runs).
- **Wait timers** (for example 15 minutes after staging).
- **Branch/tag restrictions** (only `main` or `v*` tags may deploy to production).
- **Environment secrets and variables** available only to jobs targeting that environment, so a PR workflow can never read production credentials.
- **Deployment history**, showing which commit is in each environment.

Approvals should add value: a human looking at a staging demo or a risky migration. If approvers click "approve" without looking, automate the check instead (smoke tests, SLO checks) and remove the manual step.

## Configuration per environment

- The artifact reads configuration from **environment variables** or mounted files at runtime (twelve-factor).
- Non-secret config in the repository (per-environment files, Helm values, Kustomize overlays) so changes are reviewed.
- Secrets in the environment's secret store or a secrets manager, never in the repository.
- Feature flags for behaviour that differs per environment or user group.

## Preview environments

Each pull request gets a temporary deployment (`pr-123.preview.example.com`): Vercel, Netlify, Render and Heroku-style platforms do this automatically; on Kubernetes, tools like Argo CD ApplicationSets or simple namespace-per-PR workflows. Clean them up automatically to control cost, and seed them with test data.

## Common mistakes

- **Building separately for each environment.**
- **Production secrets available to every workflow.**
- **Staging that differs wildly from production**, so it gives false confidence.
- **Rubber-stamp approvals** that slow delivery without catching anything.

## Try it

1. A pull request from a contributor modifies the workflow to print `${{ secrets.PROD_DB_PASSWORD }}`. How do environments help prevent the leak?
2. Your staging uses SQLite while production uses PostgreSQL. What problems could reach production?

Possible answers: 1. Put the secret in the `production` environment with branch restrictions (only `main`) and required reviewers; jobs from PR branches can't access it, and workflows on pull requests from forks don't receive secrets at all. 2. SQL dialect differences, migrations that work in SQLite but fail or lock tables in PostgreSQL, different transaction and locking behaviour, case sensitivity and type differences, and performance issues; use PostgreSQL in staging (and in CI integration tests).

## Summary

- Preview, dev, staging and production environments with increasing confidence; staging close to production.
- Promote one artifact digest through environments with smoke tests between them.
- Environments give approvals, timers, branch restrictions, scoped secrets and deployment history.
- Runtime configuration per environment, secrets in secret stores, and automatic preview environments for PRs.

## Key terms

- **Environment:** A deployment target with its own configuration and rules.
- **Promotion:** Moving the same artifact to the next environment.
- **Deployment gate:** A check or approval required before deploying.
- **Smoke test:** A quick test that the deployment basically works.
- **Preview environment:** A temporary deployment for a pull request.
