---
title: Continuous integration
module: 4
position: 1
minutes: 40
objectives:
  - Explain continuous integration and why teams run tests automatically
  - Write a GitHub Actions workflow that runs tests on every push and pull request
  - Read workflow results and fix a failing check
  - Require passing checks before merging, and use secrets and permissions safely
skills: [continuous-integration]
sources:
  - title: "GitHub Docs: Understanding GitHub Actions"
    url: https://docs.github.com/en/actions/get-started/understand-github-actions
  - title: "GitHub Docs: Building and testing Python"
    url: https://docs.github.com/en/actions/tutorials/build-and-test-code/python
  - title: "actions/checkout"
    url: https://github.com/actions/checkout
  - title: "actions/setup-python"
    url: https://github.com/actions/setup-python
  - title: "GitHub Docs: Using secrets in GitHub Actions"
    url: https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets
  - title: "pytest documentation: Get started"
    url: https://docs.pytest.org/en/stable/getting-started.html
---

## Why this matters

"It works on my machine" is the oldest excuse in software. **Continuous integration (CI)** means every change is automatically built and tested on a clean machine as soon as it's pushed, so broken code is caught in minutes, before it reaches `main` and before anyone else pulls it. CI is also what makes a "required check" on a pull request possible. This Academy itself works this way: every push runs its whole test suite on GitHub Actions, and the site is only deployed once those checks pass.

## Tests first

CI runs whatever checks you give it; the most important are **automated tests**. The tip calculator already has `test_tip.py` from module 2. Add a test for `split` too:

```python
from tip import split, tip, total


def test_tip():
    assert tip(48.50, 15) == 7.28


def test_total():
    assert total(48.50, 15) == 55.78


def test_split():
    assert split(48.50, 15, 2) == 27.89
```

Run them locally with **pytest** (install it with `pip install pytest`); it finds files named `test_*.py` and runs every function starting with `test_`:

```text
$ pytest
test_tip.py ...                                                          [100%]

============================== 3 passed in 0.01s ===============================
```

Always run the tests yourself before pushing. CI is the safety net, not the first check.

## GitHub Actions in three words

| Term | Meaning |
| --- | --- |
| **Workflow** | An automated process, defined in a YAML file in `.github/workflows/` |
| **Event** | What starts it: a push, a pull request, a schedule, a button press |
| **Job** | A set of steps that runs on a fresh virtual machine (a **runner**), such as `ubuntu-latest` |
| **Step** | One command (`run:`) or one reusable **action** (`uses:`) |

## Your first workflow

Create the folder and a file `.github/workflows/tests.yml`:

```bash
mkdir -p .github/workflows
```

```yaml
name: Tests

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.13"
      - run: pip install pytest
      - run: pytest
```

Line by line:

- `name:` is how the workflow appears in GitHub's **Actions** tab.
- `on:` lists the events: every push to `main`, and every pull request.
- `permissions: contents: read` gives the workflow's automatic access token only read access to the code: least privilege, as in the Cybersecurity course.
- `jobs: test:` defines one job called `test`, running on GitHub's Ubuntu machine.
- `actions/checkout@v7` downloads your repository onto the runner; `actions/setup-python@v7` installs the Python version you ask for. The `@v7` pins the action's major version.
- The two `run:` steps install pytest and run the tests. If any command fails (a test fails, so pytest exits with an error), the step fails, the job fails, and the check turns red.

YAML is indentation-sensitive: use spaces (never tabs), and keep items lined up exactly as shown. Commit and push the workflow:

```bash
git add .github/workflows/tests.yml test_tip.py
git commit -m "Run tests on GitHub Actions"
```

```text
git push
```

Open the repository's **Actions** tab on GitHub: the workflow runs within seconds. Click it to see each step's output, the same pytest output you saw locally. A green check mark appears next to the commit.

## When a check fails

Suppose someone "simplifies" the tip formula and accidentally divides by 10 instead of 100, then opens a pull request. The workflow runs on the pull request, and the `test` check turns red. The job log shows exactly what broke:

```text
E       assert 72.75 == 7.28
E        +  where 72.75 = tip(48.5, 15)

test_tip.py:5: AssertionError
...
=========================== short test summary info ============================
FAILED test_tip.py::test_tip - assert 72.75 == 7.28
FAILED test_tip.py::test_total - assert 121.25 == 55.78
FAILED test_tip.py::test_split - assert 60.62 == 27.89
============================== 3 failed in 0.02s ===============================
```

The fix: reproduce it locally (`pytest`), correct the code, commit and push to the **same branch**. The workflow runs again on the new commit, and the check turns green.

## Requiring checks before merging

A red check is only a warning unless you make it a rule. In **Settings → Branches** (a branch protection rule or ruleset for `main`), turn on **Require status checks to pass before merging** and select the `test` check. Combined with "require a pull request" from the last lesson:

- nobody pushes untested code straight to `main`;
- pull requests can't be merged until the tests pass.

## Useful next steps

**Test several versions** with a **matrix**: the job runs once for each value.

```yaml
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.12", "3.13"]
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: ${{ matrix.python-version }}
      - run: pip install pytest
      - run: pytest
```

**More checks in the same workflow:** a linter or formatter check (such as `ruff check .`), a dependency audit (`pip-audit`), a build step. Each step that fails turns the check red.

**Secrets:** never put keys in workflow files. Add them under **Settings → Secrets and variables → Actions**, and use them as `${{ secrets.EXCHANGE_API_KEY }}`, for example as an environment variable of a step. GitHub hides their values in logs.

**Continuous delivery and deployment (CD):** once tests pass on `main`, the next step deploys automatically. Hosting platforms such as Render can deploy every push to `main`, and can be set to wait until the CI checks have passed, so a failing commit never goes live. This Academy's hosting is set up exactly like that.

> [!TIP]
> Keep CI fast: a run that takes 2 minutes gets watched; a run that takes 40 gets ignored. Install only what you need and run the quickest checks first.

## Try it

1. Add `test_split` to your tests and run `pytest` locally.
2. Add the workflow to your tip calculator on GitHub, push, and watch it run in the Actions tab.
3. On a branch, break `tip()` on purpose, open a pull request, and look at the failing check and its log. Fix it with a new commit on the same branch.
4. Require the `test` check on `main` with a branch protection rule or ruleset, then try to merge a pull request with a failing test.
5. Change the workflow to a matrix over two Python versions. How many jobs run now?

## Summary

- CI runs builds and tests automatically on a clean machine for every push and pull request.
- A GitHub Actions workflow is a YAML file in `.github/workflows/`: events (`on`), jobs, and steps (`uses:` actions and `run:` commands).
- `actions/checkout` gets the code, `actions/setup-python` installs Python; a failing command fails the check.
- Fix failures locally, push to the same branch, and require passing checks before merging.
- Use least-privilege `permissions`, repository secrets, matrices and fast checks.

## Key terms

- **Continuous integration (CI):** Automatically building and testing every change.
- **Workflow:** An automated process defined in a YAML file in .github/workflows.
- **Runner:** The machine that runs a workflow's jobs.
- **Action:** A reusable step, such as actions/checkout.
- **Status check:** A pass or fail result shown on commits and pull requests.
- **Continuous deployment (CD):** Automatically deploying changes that pass CI.
