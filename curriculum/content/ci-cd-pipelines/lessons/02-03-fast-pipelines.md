---
title: Fast pipelines
module: 2
position: 3
minutes: 30
objectives:
  - Measure where pipeline time goes
  - Speed up pipelines with caching, parallelism, test splitting and selective runs
  - Build Docker images faster with layer caching
skills: [ci-pipelines]
sources:
  - title: "GitHub Docs: Caching dependencies to speed up workflows"
    url: https://docs.github.com/en/actions/writing-workflows/choosing-what-your-workflow-does/caching-dependencies-to-speed-up-workflows
  - title: "Docker Docs: Cache management with GitHub Actions"
    url: https://docs.docker.com/build/ci/github-actions/cache/
  - title: "GitHub Docs: Workflow syntax, paths filters"
    url: https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions#onpushpull_requestpull_request_targetpathspaths-ignore
---

## Why this matters

A 40-minute pipeline means developers switch to other work, batch changes together and wait hours for small fixes; CI's fast feedback is lost. Cutting it to 8 minutes changes how a team works, and often saves real money in CI minutes.

## Measure first

Look at job and step durations (the Actions run summary, GitLab's pipeline graph, or exported timings). Typical time sinks: installing dependencies, building images, one long test job, waiting for runners, and jobs that run although nothing relevant changed.

## Cache dependencies

```yaml
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip                      # caches pip downloads keyed on requirements files

      - uses: actions/cache@v4            # generic cache for anything else
        with:
          path: ~/.cache/pre-commit
          key: pre-commit-${{ runner.os }}-${{ hashFiles('.pre-commit-config.yaml') }}
```

Key caches on lock files so they refresh when dependencies change. setup-node, setup-java, setup-go and others have the same `cache:` option.

## Parallelise

- Independent jobs (lint, unit tests, security scans, builds) run in parallel by default; only add `needs:` for real dependencies.
- **Split long test suites** across several runners:

```yaml
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        shard: [1, 2, 3, 4]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12", cache: pip }
      - run: pip install -e ".[test]" pytest-split
      - run: pytest -q --splits 4 --group ${{ matrix.shard }}
```

- Within one runner, run tests in parallel processes (`pytest -n auto` with pytest-xdist, Jest workers).

## Run only what changed

```yaml
on:
  pull_request:
    paths:
      - "backend/**"
      - ".github/workflows/backend.yml"
```

In monorepos, path filters (or tools like Nx, Turborepo, Bazel, Pants) run only the affected projects' jobs. Keep one always-run "required" job that summarises results, so branch protection still works when some jobs are skipped.

## Faster Docker builds

```yaml
      - uses: docker/setup-buildx-action@v3
      - uses: docker/build-push-action@v6
        with:
          context: .
          push: false
          tags: shop-api:${{ github.sha }}
          cache-from: type=gha
          cache-to: type=gha,mode=max
```

Plus a cache-friendly Dockerfile (dependencies before source code, multi-stage, small base images; see the Docker course), and a `.dockerignore`.

## Other tricks

- **Fail fast:** cheap checks first; stop later stages when early ones fail.
- **Cancel outdated runs** with `concurrency`.
- **Bigger runners** (more CPU) for CPU-bound builds can be cheaper overall if they cut time a lot.
- **Shallow clones** (the default `fetch-depth: 1`) unless history is needed.
- Move slow, rarely failing suites (full E2E, performance) to post-merge or nightly pipelines.

## Common mistakes

- **Optimising without measuring.**
- **Caches keyed wrongly**, never hit or never refreshed.
- **Skipping jobs with path filters** in a way that breaks required checks.
- **Sharding tests that share state**, producing new flaky failures.

## Try it

1. A pipeline spends 6 minutes on `npm install` in each of 5 jobs. What do you do?
2. A monorepo with `frontend/` and `backend/` runs all tests for every change. How do you run only what's needed while keeping branch protection reliable?

Possible answers: 1. Enable `cache: npm` in setup-node (keyed on `package-lock.json`), use `npm ci`, and consider installing once and sharing via artifact or a single job that runs several commands. 2. Use separate workflows or jobs with `paths` filters (or a changed-files step) for frontend and backend, plus an always-running summary job that is the required check and fails if any triggered job failed.

## Summary

- Measure pipeline time first.
- Cache dependencies keyed on lock files; parallelise jobs and shard tests; run only what changed.
- Speed up Docker builds with BuildKit caching and good Dockerfiles.
- Fail fast, cancel outdated runs, and move slow suites after merge.

## Key terms

- **Cache key:** The identifier deciding when a cache is reused or rebuilt.
- **Test sharding:** Splitting a test suite across several runners.
- **Path filter:** Running a workflow only when certain files change.
- **Monorepo:** One repository containing several projects.
- **BuildKit cache:** Docker's build cache, which can be stored for CI reuse.
