---
title: Coverage and continuous integration
module: 6
position: 1
minutes: 25
objectives:
  - Measure statement and branch coverage with coverage.py
  - Read a coverage report and use it to find untested code
  - Explain what coverage can and can't tell you
  - Run tests automatically on every push with GitHub Actions
skills: [continuous-integration, pytest-automation]
sources:
  - title: "Coverage.py documentation"
    url: https://coverage.readthedocs.io/en/latest/
  - title: "Coverage.py: Branch coverage measurement"
    url: https://coverage.readthedocs.io/en/latest/branch.html
  - title: "GitHub Docs: Building and testing Python"
    url: https://docs.github.com/en/actions/tutorials/build-and-test-code/python
  - title: "GitHub Docs: About protected branches"
    url: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches
---

## Why this matters

Two questions come up in every team that writes tests. First: **which parts of the code do our tests never touch?** That's what coverage tools measure. Second: **how do we make sure the tests are actually run**, every time, by everyone? That's what continuous integration does. Together they turn a folder of tests into a safety net the whole team relies on.

## Code coverage

**Code coverage** measures which parts of your code ran while the tests ran. For Python, the standard tool is **coverage.py**. Install it in your virtual environment:

```bash
python -m pip install coverage
```

Then run your tests through it, and ask for a report:

```bash
coverage run -m pytest
coverage report -m
```

The report looks like this example from the coverage.py documentation:

```text
Name                      Stmts   Miss  Cover   Missing
-------------------------------------------------------
my_program.py                20      4    80%   33-35, 39
my_other_module.py           56      6    89%   17-23
-------------------------------------------------------
TOTAL                        76     10    87%
```

- **Stmts:** the number of statements in the file.
- **Miss:** how many of them never ran during the tests.
- **Cover:** the percentage that ran.
- **Missing** (shown with `-m`): the line numbers that never ran. These are your untested code.

`coverage html` writes a report you can open in a browser (`htmlcov/index.html`), with untested lines highlighted in your source code. That's usually the most useful view.

Many projects use the **pytest-cov** plugin instead, which does the same thing in one step: `pytest --cov=myproject --cov-report=term-missing`.

### Branch coverage

Statement coverage can be misleading. The coverage.py documentation uses an example like this:

```python
def my_partial_fn(x):
    if x:
        y = 10
    return y


my_partial_fn(1)
```

With `x = 1`, every line runs: 100% statement coverage. But the case where the `if` is **false** never ran, and in that case `y` doesn't exist and the function crashes. **Branch coverage** checks that every decision went **both** ways. Turn it on with `--branch`:

```bash
coverage run --branch -m pytest
coverage report -m
```

Lines with a branch that only went one way are reported as **partial**. For anything with `if` statements, branch coverage is the more honest number.

### What coverage tells you, and what it doesn't

Coverage is a great tool for finding **untested code**. If the code that handles refunds shows 0%, you've learned something important.

But high coverage doesn't mean good tests:

- A test that calls every function **without any asserts** gives high coverage and checks nothing.
- Coverage can't tell you about **missing** code: if nobody wrote the check for negative amounts, there's no line to be uncovered.
- 100% coverage of the ticket function from lesson 3.1 is possible without ever testing age 17.

So use coverage to **find gaps**, then design tests for them with the techniques you've learned. Many teams set a minimum (for example `coverage report --fail-under=80`) to stop coverage from falling, but treat the number as a warning light, not a goal. Chasing 100% often produces tests written only to touch lines.

## Continuous integration

**Continuous integration** (CI) means that every change pushed to the shared repository is automatically built and tested on a clean machine. If the tests fail, everyone sees it straight away, and the change can be fixed before it reaches the main branch or users.

CI solves problems you've already met:

- "It works on my machine": CI runs on a fresh machine, so hidden dependencies on your laptop (lesson 5.1) show up.
- "I forgot to run the tests": CI never forgets.
- It runs the **full** suite, even if you only ran a few tests locally (lesson 4.2).

### GitHub Actions

GitHub's built-in CI is **GitHub Actions**. You describe a **workflow** in a YAML file in the folder `.github/workflows/` of your repository. A minimal workflow for a Python project with pytest, `.github/workflows/tests.yml`:

```yaml
name: Tests

on:
  push:
  pull_request:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Install dependencies
        run: python -m pip install pytest
      - name: Run tests
        run: python -m pytest -v
```

What each part means:

- **`on`:** when the workflow runs: on every push and every pull request.
- **`jobs` / `test`:** one job, named `test`, run on a fresh Ubuntu Linux machine provided by GitHub.
- **`steps`:** in order: get your code (`actions/checkout`), install Python (`actions/setup-python`), install pytest, run the tests.

If `pytest` exits with a failure, the step fails, the job fails, and GitHub shows a red ✗ next to the commit and on the pull request, with the full pytest output in the **Actions** tab. A green ✓ means all tests passed.

Real projects usually list their dependencies in a `requirements.txt` file and install them with `pip install -r requirements.txt`. GitHub's documentation ("Building and testing Python") shows more options, such as testing on several Python versions with a **matrix**, and caching installed packages so runs are faster. Action versions (the `@v4` and `@v5`) change over time; the documentation shows the current ones.

### Protecting the main branch

CI is most powerful together with **branch protection**: repository settings that require the CI checks to pass before a pull request can be merged into `main`. Then a change that breaks the tests simply can't be merged. You can set this up in the repository's settings on GitHub ("Branches" or "Rules"); the GitHub documentation on protected branches explains the options.

## Common mistakes

- **Treating coverage as a goal.** Tests written only to raise the number usually assert little. Use coverage to find gaps.
- **Measuring only statement coverage.** Use `--branch` for code with decisions.
- **Ignoring a red CI build.** A failing main branch blocks everyone. Fix it first, or revert the change.
- **CI that depends on secrets or services nobody configured.** Keep unit tests self-contained (lesson 5.2), so CI can run them anywhere.
- **Committing generated files** such as `.coverage`, `htmlcov/` and `.pytest_cache/`. Add them to `.gitignore`.

## Try it

Your coverage report shows `refunds.py   40   12   70%   18-29`. Lines 18–29 are the branch that handles refunds for orders older than 30 days.

1. What does this tell you?
2. What would you do next?
3. If coverage reached 100%, would refunds be fully tested?

Possible answers:

1. No test ever exercises refunds for orders older than 30 days.
2. Design tests for that rule, using boundary values: orders exactly 30 and 31 days old, plus a typical older order. Then check the report again.
3. Not necessarily. Coverage shows the lines ran, not that the tests check the right results or that every rule (including ones nobody implemented) is covered.

## Summary

- coverage.py shows which lines your tests ran (`coverage run -m pytest`, `coverage report -m`, `coverage html`); use `--branch` to check both sides of every decision.
- Coverage finds untested code; it can't prove tests are good or find missing code.
- Continuous integration runs the full test suite on a clean machine for every push and pull request.
- A GitHub Actions workflow in `.github/workflows/` checks out the code, sets up Python, installs dependencies and runs pytest; branch protection blocks merging when it fails.

## Key terms

- **Code coverage:** The share of code that ran during the tests.
- **Statement coverage:** Coverage measured by lines or statements run.
- **Branch coverage:** Coverage of both outcomes of every decision, such as an `if`.
- **Continuous integration (CI):** Automatically building and testing every change in a shared repository.
- **Workflow:** A GitHub Actions automation defined in a YAML file in `.github/workflows/`.
- **Branch protection:** Repository rules, such as requiring passing checks before merging.
