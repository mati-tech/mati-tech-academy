---
title: Coverage and CI for a real repository
kind: homework
submit: [link, text]
points: 20
minutes: 60
---

## Task

Use a small project with tests: one from an earlier practice task, or the ticket-price example from lesson 3.1.

1. **Coverage.** Install coverage.py and run `coverage run --branch -m pytest` and `coverage report -m`. Copy the report.
2. **Close a gap.** Find at least one missing line or partial branch, write a test that covers it (choose its input deliberately, not at random), and run the report again.
3. **Repository.** Put the project on GitHub, with a `.gitignore` that excludes `.venv/`, `__pycache__/`, `.pytest_cache/`, `.coverage` and `htmlcov/`.
4. **CI.** Add `.github/workflows/tests.yml` that runs your tests on every push and pull request. Push and check that the workflow runs and passes in the Actions tab.
5. **See it fail.** Create a branch, break one function on purpose, push, and open a pull request. Check that CI shows a failure on the pull request. Then close the pull request without merging (or fix it).

## What to hand in

- A link to the repository and a link to the failing pull request (it can be closed).
- As text: both coverage reports, the test you added for the gap with one sentence on why you chose its input, and your workflow file.

## How it's graded

| Criterion | Points |
| --- | --- |
| Coverage run with `--branch`; before and after reports shown | 4 |
| A deliberate test that closes a real gap, with a sensible explanation | 4 |
| Repository with a correct `.gitignore` (no virtual environment or generated files committed) | 3 |
| Working workflow that runs on push and pull request, with a green run | 5 |
| A pull request showing the failing check | 4 |
