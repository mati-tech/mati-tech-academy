---
title: Pipelines, runners and workflows
module: 1
position: 2
minutes: 30
objectives:
  - Describe triggers, jobs, steps, runners, artifacts and caches
  - Read and write GitHub Actions workflows
  - Compare with GitLab CI's equivalent concepts
skills: [ci-pipelines]
sources:
  - title: "GitHub Docs: Understanding GitHub Actions"
    url: https://docs.github.com/en/actions/about-github-actions/understanding-github-actions
  - title: "GitHub Docs: Workflow syntax"
    url: https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions
  - title: "GitLab Docs: CI/CD YAML syntax reference"
    url: https://docs.gitlab.com/ci/yaml/
---

## Why this matters

Every CI/CD system (GitHub Actions, GitLab CI, Jenkins, Azure Pipelines, CircleCI) uses the same handful of ideas with different names. Learn them once and you can read and fix any pipeline, which is a daily task in most development teams.

## The concepts

| Concept | Meaning |
| --- | --- |
| **Trigger (event)** | What starts the pipeline: a push, pull request, tag, schedule, manual run, another workflow |
| **Workflow / pipeline** | A set of jobs defined in a file in the repository |
| **Job** | A unit of work that runs on one runner; jobs can run in parallel or depend on each other |
| **Step** | One command or reusable action within a job, run in order |
| **Runner / agent** | The machine (VM or container) that executes jobs; hosted by the provider or self-hosted |
| **Artifact** | A file produced by a job and kept (test reports, builds) or passed to later jobs |
| **Cache** | Saved files (dependencies) reused to speed up later runs |
| **Secret / variable** | Configuration and credentials injected at runtime |
| **Environment** | A deployment target (staging, production) with its own secrets and protection rules |

## A GitHub Actions workflow

Workflows live in `.github/workflows/*.yml`:

```yaml
name: ci

on:
  push:
    branches: [main]
  pull_request:
  workflow_dispatch:            # manual "Run workflow" button

permissions:
  contents: read                # least privilege for the automatic token

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4                 # a reusable action
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
      - run: pip install -r requirements.txt
      - run: pytest -q --junitxml=report.xml        # a shell command
      - uses: actions/upload-artifact@v4
        if: always()                                # upload even if tests failed
        with:
          name: test-report
          path: report.xml

  build:
    needs: test                 # runs only after test succeeds
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: docker build -t shop-api:${{ github.sha }} .
```

- `on:` triggers; `jobs:` run in parallel unless `needs:` creates an order.
- `uses:` runs a published **action** (pin versions; see module 5); `run:` runs shell commands.
- `${{ ... }}` expressions read **contexts**: `github.sha`, `github.ref_name`, `secrets.X`, `vars.X`, `matrix.X`.
- `if:` conditions control steps and jobs (`if: github.ref == 'refs/heads/main'`).
- Each job starts on a **fresh runner**: files from one job aren't in the next unless passed as artifacts.

Logs, durations and artifacts appear in the repository's **Actions** tab; status checks appear on pull requests.

## The same in GitLab CI

```yaml
# .gitlab-ci.yml
stages: [test, build]

test:
  stage: test
  image: python:3.12
  script:
    - pip install -r requirements.txt
    - pytest -q --junitxml=report.xml
  artifacts:
    when: always
    reports:
      junit: report.xml

build:
  stage: build
  image: docker:27
  services: [docker:27-dind]
  script:
    - docker build -t shop-api:$CI_COMMIT_SHA .
  rules:
    - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
```

Stages run in order; jobs in a stage run in parallel; `rules:` decide when jobs run. Jenkins uses a `Jenkinsfile` with `stages` and `steps`; the ideas are the same.

## Runners

- **Hosted runners** (GitHub-hosted, GitLab SaaS): no maintenance, clean every time; billed per minute beyond free quotas (public repositories are free on GitHub).
- **Self-hosted runners:** your own machines; needed for special hardware, private networks or cost at scale. You must secure and update them, and never use them for untrusted pull requests from public forks (module 5).

## Common mistakes

- **Assuming files persist between jobs.**
- **Unpinned third-party actions** and broad default token permissions.
- **Everything in one giant job**, so nothing runs in parallel and failures are hard to read.
- **Secrets printed in logs** by debug commands.

## Try it

1. Write the `on:` block for a workflow that runs on pull requests to `main`, on pushes of tags like `v1.2.3`, and every night at 02:00 UTC.
2. A `deploy` job can't find the `dist/` folder built in the `build` job. Why, and how do you fix it?

Possible answers: 1. `on: { pull_request: { branches: [main] }, push: { tags: ["v*.*.*"] }, schedule: [{ cron: "0 2 * * *" }] }` (written as YAML blocks). 2. Jobs run on separate fresh runners; upload `dist/` with `actions/upload-artifact` in `build` and download it with `actions/download-artifact` in `deploy` (which `needs: build`).

## Summary

- Pipelines are triggered workflows of jobs made of steps, running on runners, producing artifacts and using caches, secrets and environments.
- GitHub Actions: YAML in `.github/workflows`, `on`, `jobs`, `needs`, `steps` with `uses`/`run`, expressions and conditions.
- GitLab CI and Jenkins express the same concepts with stages and scripts.
- Hosted runners are simple; self-hosted runners need security care.

## Key terms

- **Workflow:** An automated process defined in YAML in the repository.
- **Job / step:** A unit of work on a runner / one action or command in it.
- **Runner:** The machine executing jobs.
- **Action:** A reusable step published for GitHub Actions.
- **Artifact:** A stored output of a job.
- **Context:** Data available to expressions, such as `github.sha`.
