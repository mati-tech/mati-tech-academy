---
title: Your first CI pipeline
module: 1
position: 3
minutes: 35
objectives:
  - Build a pipeline that lints and tests on every push and pull request
  - Test across versions and operating systems with a matrix
  - Protect the main branch with required status checks
  - Read failures and reproduce them locally
skills: [ci-pipelines]
sources:
  - title: "GitHub Docs: Building and testing Python"
    url: https://docs.github.com/en/actions/use-cases-and-examples/building-and-testing/building-and-testing-python
  - title: "GitHub Docs: About protected branches"
    url: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches
  - title: "Ruff documentation"
    url: https://docs.astral.sh/ruff/
---

## Why this matters

The first pipeline is where CI pays off immediately: no more "works on my machine", no more broken main branch discovered days later, and reviewers can trust that the code at least builds and passes tests before they read it.

## The project

A small Python package with tests:

```text
shop/
  pricing.py
tests/
  test_pricing.py
pyproject.toml          # dependencies, ruff and pytest settings
.github/workflows/ci.yml
```

```python
# shop/pricing.py
def apply_discount(price: float, percent: float) -> float:
    if not 0 <= percent <= 100:
        raise ValueError("percent must be between 0 and 100")
    return round(price * (1 - percent / 100), 2)
```

```python
# tests/test_pricing.py
import pytest
from shop.pricing import apply_discount

def test_discount():
    assert apply_discount(200, 15) == 170.0

def test_invalid_percent():
    with pytest.raises(ValueError):
        apply_discount(100, 120)
```

## The workflow

```yaml
# .github/workflows/ci.yml
name: ci

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

concurrency:                       # cancel older runs of the same branch or PR
  group: ci-${{ github.ref }}
  cancel-in-progress: true

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install ruff
      - run: ruff check .
      - run: ruff format --check .

  test:
    runs-on: ${{ matrix.os }}
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, windows-latest]
        python: ["3.11", "3.12", "3.13"]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python }}
          cache: pip
      - run: pip install -e ".[test]"
      - run: pytest -q
```

- `lint` and `test` run **in parallel**; the matrix creates 6 test jobs (2 OS × 3 versions).
- `fail-fast: false` lets all matrix jobs finish so you see every failure.
- `concurrency` avoids wasting minutes on outdated commits.
- Only test the combinations you actually support; matrices multiply cost.

## Protect the main branch

In repository **Settings → Branches** (or rulesets), for `main`:

- Require a pull request before merging, with at least one approval.
- **Require status checks to pass:** select `lint` and the `test` jobs.
- Require branches to be up to date (or use a **merge queue** for busy repositories).
- Block force pushes and deletions.

Now nothing reaches `main` without passing CI. This rule is what turns a pipeline from "nice information" into a quality gate.

## When the pipeline fails

1. Open the failed job in the Actions tab and read the **first** error (later errors are often consequences).
2. **Reproduce locally** with the same commands (`ruff check .`, `pytest -q`) and versions; tools like `act` run GitHub workflows locally, and dev containers make local and CI environments match.
3. Fix it in the branch; the pipeline reruns on push.
4. If a failure is **flaky** (passes on rerun), don't just rerun forever: record it and fix or quarantine the test (lesson 2.1).

Also add the same checks as **pre-commit hooks** (`pre-commit` with ruff) so developers catch problems before pushing; CI remains the authority.

## Common mistakes

- **Pipelines only on `main`**, so problems are found after merging.
- **No branch protection**, so red pipelines get merged anyway.
- **Huge matrices** testing combinations nobody uses.
- **"It passes locally"** without matching versions.

## Try it

1. Add a job that only runs when a pull request targets `main` and checks that `CHANGELOG.md` was modified. Which trigger and condition would you use?
2. A test passes on Ubuntu but fails on Windows with a path error. What's likely wrong in the code?

Possible answers: 1. Trigger `pull_request` with `branches: [main]`, and a step that runs `git diff --name-only origin/${{ github.base_ref }}...HEAD | grep -q CHANGELOG.md` after checking out with `fetch-depth: 0`. 2. Hard-coded `/` separators or assumptions about case-sensitive paths; use `pathlib.Path` and `os.path.join`, and avoid assuming Unix-only behaviour.

## Summary

- A first pipeline lints and tests every push and pull request, in parallel jobs, with a matrix for supported versions.
- Cancel outdated runs with concurrency; keep permissions minimal.
- Branch protection with required checks makes CI a real gate.
- Read the first error, reproduce locally, fix flaky tests instead of rerunning blindly.

## Key terms

- **Status check:** A pipeline result shown on a commit or pull request.
- **Matrix:** Running a job across combinations of variables.
- **Branch protection / ruleset:** Rules required before changes reach a branch.
- **Merge queue:** Tests changes in merge order before they land on main.
- **Pre-commit hook:** A check run locally before each commit.
