---
title: Test suite for an existing API
kind: homework
submit: [link, text]
points: 15
minutes: 120
---

## Task

Take one of your earlier APIs from this course (events, library or notes).

1. Set up `conftest.py` with a fresh in-memory database per test using `dependency_overrides`.
2. Write at least 15 tests covering:
   - every endpoint's happy path with the correct status code;
   - validation boundaries (one just inside and one just outside each limit you chose);
   - 404 for missing resources and 409 for conflicts;
   - at least three authorisation rules (if the API has users);
   - response shape (required fields present, internal fields absent).
3. Measure coverage with `pytest --cov=app` (install `pytest-cov`) and report the percentage. Name one important line or branch that isn't covered and add a test for it.
4. Add a GitHub Actions workflow that runs the tests on every push and pull request. Show a passing run.
5. Break something on purpose (for example remove an ownership check), show the failing test, then fix it.

## What to hand in

A link to the repository and the CI run, plus the coverage report and the failing/fixed test output.

## How it's graded

| Criterion | Points |
| --- | --- |
| Correct fixtures and independent tests | 3 |
| At least 15 meaningful tests across the listed categories | 6 |
| Coverage measured and improved | 2 |
| Working CI workflow | 2 |
| Demonstrated regression caught by a test | 2 |
