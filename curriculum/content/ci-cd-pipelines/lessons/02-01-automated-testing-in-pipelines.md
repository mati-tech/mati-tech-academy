---
title: Automated testing in pipelines
module: 2
position: 1
minutes: 30
objectives:
  - Order test stages for fast feedback using the test pyramid
  - Run integration tests with real dependencies in CI
  - Handle flaky tests and use coverage sensibly
  - Publish test reports to pull requests
skills: [ci-pipelines]
sources:
  - title: "Martin Fowler: The Practical Test Pyramid"
    url: https://martinfowler.com/articles/practical-test-pyramid.html
  - title: "GitHub Docs: About service containers"
    url: https://docs.github.com/en/actions/use-cases-and-examples/using-containerized-services/about-service-containers
  - title: "Google Testing Blog: Flaky Tests at Google and How We Mitigate Them"
    url: https://testing.googleblog.com/2016/05/flaky-tests-at-google-and-how-we.html
---

## Why this matters

A pipeline is only as trustworthy as its tests. Too few tests and bugs reach users; slow or flaky tests and developers stop waiting for, or believing, the pipeline. The goal is **fast, reliable feedback** on every change, with deeper checks where they're worth the time.

## The test pyramid in CI

```text
            /  E2E / UI  \           few, slow, run on staging or nightly
           / contract & API \
          /   integration     \       real DB, queue; some per PR
         /      unit tests      \     many, fast, every push
```

Order pipeline stages so the **cheapest, most likely to fail** checks run first:

1. Lint, format, type checks (seconds).
2. Unit tests (seconds to a couple of minutes).
3. Integration tests with real dependencies (minutes).
4. Build the artifact.
5. Deploy to staging, then end-to-end and smoke tests.

A pull request should get its main signal in **under about 10 minutes**; longer pipelines get ignored or batched, which defeats CI.

## Integration tests with service containers

Test against a real database, not mocks of it:

```yaml
jobs:
  integration:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:17
        env:
          POSTGRES_PASSWORD: test
          POSTGRES_DB: shop_test
        ports: ["5432:5432"]
        options: >-
          --health-cmd "pg_isready -U postgres"
          --health-interval 5s --health-retries 10
    env:
      DATABASE_URL: postgresql://postgres:test@localhost:5432/shop_test
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12", cache: pip }
      - run: pip install -e ".[test]"
      - run: alembic upgrade head          # run migrations exactly as in production
      - run: pytest -q tests/integration
```

The password here is a throwaway value for a disposable container, not a real secret. **Testcontainers** libraries start containers from the tests themselves and work the same locally and in CI.

## Flaky tests

A **flaky test** sometimes passes and sometimes fails without code changes: timing assumptions, shared state between tests, test order, network calls to real services, time zones, random data. Each flaky failure teaches the team to ignore red pipelines.

- Detect: rerun reports, tools that track test history (most CI platforms and test reporters do this).
- **Quarantine** known flaky tests (run them separately, non-blocking) with an owner and a deadline to fix.
- Fix causes: wait for conditions instead of `sleep`, isolate data per test, fake time and randomness with fixed seeds, replace external calls with test doubles or local containers.
- Don't auto-retry every failing test forever: it hides real intermittent bugs.

## Coverage

Coverage shows which lines tests execute. Useful to find **untested areas** and to stop coverage from **dropping** in a pull request (diff coverage). Not useful as a target in itself: 100% coverage of trivial assertions proves little. A reasonable rule is "new and changed code must be tested", checked in review and with diff coverage.

## Reporting

Publish results where people look:

```yaml
      - run: pytest -q --junitxml=report.xml --cov=shop --cov-report=xml
      - uses: actions/upload-artifact@v4
        if: always()
        with: { name: test-results, path: "report.xml\ncoverage.xml" }
```

Test-report actions or GitLab's `reports: junit` show failed tests directly on the pull request; coverage services comment the diff coverage.

## Common mistakes

- **E2E tests for everything**, making pipelines take an hour.
- **Mocking the database** in all tests, missing real SQL and migration bugs.
- **Tolerating flaky tests.**
- **Coverage targets that encourage useless tests.**

## Try it

1. Your PR pipeline takes 35 minutes: 2 min lint, 3 min unit, 30 min E2E. How would you restructure it?
2. A test fails about 1 in 20 runs with "expected 3 items, got 2". List three possible causes.

Possible answers: 1. Run lint and unit tests (and integration tests) on every PR in parallel; run a small, critical set of E2E smoke tests on PRs and the full E2E suite after merge on staging or nightly; parallelise or shard E2E tests; fail fast so later stages don't run when early ones fail. 2. An async operation not finished when asserting (missing wait), shared database state from another test running before or in parallel, non-deterministic ordering in a query without ORDER BY (or time-based data near a boundary).

## Summary

- Order checks cheapest first; keep PR feedback around 10 minutes; run heavy E2E suites after merge or nightly.
- Test with real dependencies via service containers or Testcontainers, running migrations like production.
- Find, quarantine and fix flaky tests; don't hide them with endless retries.
- Use coverage to find gaps and protect new code, not as a vanity target; publish reports on PRs.

## Key terms

- **Test pyramid:** Many fast unit tests, fewer integration tests, few end-to-end tests.
- **Service container:** A container (such as a database) started alongside a CI job.
- **Testcontainers:** Libraries that start containers from test code.
- **Flaky test:** A test with inconsistent results without code changes.
- **Diff coverage:** Coverage measured on changed lines only.
