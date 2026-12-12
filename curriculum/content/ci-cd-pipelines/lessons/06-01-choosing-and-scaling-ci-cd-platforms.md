---
title: Choosing and scaling CI/CD platforms
module: 6
position: 1
minutes: 30
objectives:
  - Compare GitHub Actions, GitLab CI, Jenkins and other platforms
  - Scale CI with self-hosted and autoscaling runners
  - Share pipeline logic with reusable workflows and templates
  - Handle monorepos and many repositories
skills: [ci-pipelines]
sources:
  - title: "GitHub Docs: Reusing workflows"
    url: https://docs.github.com/en/actions/sharing-automations/reusing-workflows
  - title: "GitHub: Actions Runner Controller"
    url: https://docs.github.com/en/actions/hosting-your-own-runners/managing-self-hosted-runners-with-actions-runner-controller/about-actions-runner-controller
  - title: "GitLab Docs: CI/CD components"
    url: https://docs.gitlab.com/ci/components/
  - title: "Jenkins documentation: Pipeline"
    url: https://www.jenkins.io/doc/book/pipeline/
---

## Why this matters

One team's pipeline is easy. Fifty teams with two hundred repositories need consistent, secure pipelines that don't each reinvent caching, scanning and deployment, runners that scale up for the 10:00 rush and down at night, and costs someone can explain. Platform choices and shared templates make that manageable.

## The main platforms

| Platform | Strengths | Consider |
| --- | --- | --- |
| **GitHub Actions** | Built into GitHub, huge marketplace, OIDC, environments, hosted runners | Usage costs for private repos at scale; marketplace actions need vetting |
| **GitLab CI/CD** | Integrated DevSecOps platform (registry, scanning, environments) in one product, strong self-hosting | Best if you use GitLab for code |
| **Jenkins** | Very flexible, plugins for everything, fully self-hosted | Maintenance burden, plugin security, older UX; common in established enterprises |
| **Azure Pipelines**, **AWS CodePipeline/CodeBuild**, **Google Cloud Build** | Tight cloud integration | Cloud lock-in |
| **CircleCI**, **Buildkite**, **TeamCity**, **Drone/Woodpecker**, **Tekton** | Speed, hybrid runners, Kubernetes-native options | Another system to integrate |

Usually the best platform is the one integrated with where your code lives, unless you have strong reasons (compliance, existing investment).

## Runners at scale

- **Hosted runners:** zero maintenance; larger and GPU runners available; per-minute cost.
- **Self-hosted runners:** cheaper at volume, access to private networks and special hardware. Make them **ephemeral** (one job per fresh VM or container), autoscaled, isolated per trust level, patched, and without long-lived credentials.
- **Autoscaling on Kubernetes:** GitHub's Actions Runner Controller, GitLab Runner's Kubernetes executor; or cloud autoscaling groups. Scale to zero overnight.
- Watch **queue time** (jobs waiting for a runner) as a key metric: developers feel it as slowness.

## Reusable pipelines

Avoid copying 300 lines of YAML into every repository.

```yaml
# mati-tech/ci-templates/.github/workflows/python-service.yml (shared)
on:
  workflow_call:
    inputs:
      python-version: { type: string, default: "3.12" }
      image-name: { type: string, required: true }
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "${{ inputs.python-version }}", cache: pip }
      - run: pip install -e ".[test]" && pytest -q
  # … scanning, build, sign, publish jobs …
```

```yaml
# in each service repository
name: ci
on: [push, pull_request]
jobs:
  pipeline:
    uses: mati-tech/ci-templates/.github/workflows/python-service.yml@v3
    with:
      image-name: shop-api
    permissions:
      contents: read
      packages: write
      id-token: write
```

- **Reusable workflows** (whole pipelines) and **composite actions** (groups of steps) in GitHub; **CI/CD components** and `include:` in GitLab; **shared libraries** in Jenkins.
- Version templates (`@v3`) so improvements roll out deliberately; a platform team owns them.
- **Required workflows/rulesets** at the organisation level can enforce scanning on every repository.

## Monorepos and many repos

- **Monorepo:** one pipeline definition, path-based or graph-based selection of affected projects (Nx, Turborepo, Bazel, Pants), remote build caches. Great for atomic changes across projects; needs tooling to stay fast.
- **Polyrepo:** each repository simple and independent; needs shared templates, dependency update automation and versioned contracts between services.

## Cost and governance

- Track minutes by repository and workflow; kill runaway jobs with `timeout-minutes`.
- Retention policies for artifacts and logs.
- Audit who can change shared templates and runner configuration.

## Common mistakes

- **Copy-pasted pipelines** drifting apart across repositories.
- **Long-lived, shared self-hosted runners** used by every project, including untrusted code.
- **No timeouts**, so stuck jobs burn hours of runner time.
- **Changing shared templates without versioning**, breaking every repository at once.

## Try it

1. A company has 120 Python services with copied pipelines, some missing security scans. Propose a plan.
2. Self-hosted runners are cheaper, so the team wants to use them for everything including the public open-source repository. What do you advise?

Possible answers: 1. Build a versioned reusable workflow with test, scan, build, sign and publish stages owned by a platform team; migrate services to call it (a few lines each), pin to major versions, and enforce scanning with organisation-level required workflows or rulesets; track adoption and pipeline times. 2. Use hosted runners (or fully isolated ephemeral runners with no network access to internal systems) for the public repository's fork PRs; keep self-hosted runners for private repositories, make them ephemeral and autoscaled, and separate them by trust level.

## Summary

- Pick the platform integrated with your code host unless there's a strong reason; GitHub Actions, GitLab CI and Jenkins dominate.
- Scale with ephemeral, autoscaled runners; watch queue time; isolate untrusted work.
- Share logic with versioned reusable workflows, components and templates; enforce essentials at the organisation level.
- Choose monorepo tooling or polyrepo templates deliberately; control cost with timeouts and retention.

## Key terms

- **Reusable workflow:** A workflow called by other workflows.
- **Composite action:** A reusable group of steps.
- **Ephemeral runner:** A runner that handles one job and is destroyed.
- **Actions Runner Controller:** Kubernetes operator for autoscaling GitHub runners.
- **Queue time:** How long jobs wait for a runner.
