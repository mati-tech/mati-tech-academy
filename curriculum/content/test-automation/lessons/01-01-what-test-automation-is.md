---
title: What test automation is
module: 1
position: 1
minutes: 25
preview: true
objectives:
  - Explain what automated tests are for
  - Describe the test pyramid and its variants
  - Recognise the costs of automation
skills: [test-automation-frameworks]
sources:
  - title: "Ham Vocke: The practical test pyramid (martinfowler.com)"
    url: https://martinfowler.com/articles/practical-test-pyramid.html
  - title: "Google Testing Blog: Just say no to more end-to-end tests"
    url: https://testing.googleblog.com/2015/04/just-say-no-to-more-end-to-end-tests.html
  - title: "DORA: Capabilities, test automation"
    url: https://dora.dev/capabilities/test-automation/
---

## Why this matters

Teams that release often can't re-check everything by hand before each release: a regression checklist that takes two testers three days becomes impossible when you deploy daily. **Test automation** lets a computer re-run checks on every change in minutes, so developers learn about breakage while the change is still fresh in their minds. DORA's research on software delivery identifies test automation as one of the capabilities that drive both speed and stability. But automation is software too: badly designed suites are slow, flaky and expensive, and teams stop trusting them.

## What automated tests are for

- **Fast feedback**: tell a developer within minutes that a change broke something.
- **Regression safety**: keep old behaviour working while code changes.
- **Living documentation**: tests show how the system is meant to behave.
- **Enabling change**: refactoring and dependency upgrades become safe.

Automation doesn't replace human testing: exploratory testing, usability judgement and thinking about what could go wrong remain human work. Automated checks confirm what we already know to check.

## The test pyramid

```text
            /\        end-to-end (UI) tests: few, slow, realistic, brittle
           /  \
          /----\      integration / API / contract tests: more, medium speed
         /      \
        /--------\    unit tests: many, fast, precise, cheap to run
```

Many fast unit tests, fewer integration tests, and a small number of end-to-end tests through the UI. Variants exist ("testing trophy" with more integration tests for front ends; "honeycomb" for microservices), but the principle holds: test each behaviour at the lowest level that can catch its bugs, and keep slow, broad tests for the critical journeys.

## A first automated check

The example writes a tiny module and a pytest suite to a temporary folder, runs it, then introduces a bug (as a developer refactoring might) and runs the suite again:

```python
import subprocess, sys, tempfile, textwrap, os
proj = tempfile.mkdtemp()
code = textwrap.dedent('''
    def shipping_cost(total, country):
        """Free shipping over 50 in the EU, otherwise a flat fee."""
        if country in {"DE", "FR", "IT"} and total >= 50:
            return 0.0
        return 4.99 if country in {"DE", "FR", "IT"} else 14.99
''')
tests = textwrap.dedent('''
    import pytest
    from shop import shipping_cost
    @pytest.mark.parametrize("total,country,expected", [
        (49.99, "DE", 4.99), (50.00, "DE", 0.0), (120, "FR", 0.0), (60, "US", 14.99), (10, "US", 14.99)])
    def test_shipping_cost(total, country, expected):
        assert shipping_cost(total, country) == expected
''')
open(f"{proj}/shop.py", "w").write(code); open(f"{proj}/test_shop.py", "w").write(tests)
run = lambda: subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=proj, capture_output=True, text=True).stdout
print("before the change:", run().strip().splitlines()[-1])
open(f"{proj}/shop.py", "w").write(code.replace("total >= 50", "total > 50"))          # an innocent-looking "refactor"
out = run()
print("after the change: ", out.strip().splitlines()[-1])
print([l for l in out.splitlines() if l.startswith("FAILED")])
```

```text
before the change: 5 passed in 0.01s
after the change:  1 failed, 4 passed in 0.02s
['FAILED test_shop.py::test_shipping_cost[50.0-DE-0.0] - AssertionError: assert...']
```

Changing `>=` to `>` looks harmless, but the boundary test for exactly 50.00 catches it in under a second. A manual tester might never try exactly 50.00. Good automated tests encode such boundaries once and check them forever.

## The costs

Automation costs time to write, to run (CI minutes, slow suites delay everyone), to maintain (UI changes break locators; tests must change with requirements), and to investigate failures, especially **flaky** tests that fail randomly (lesson 3.3). A suite that's red half the time teaches people to ignore red. The goal is not "100% automated" but **trusted, fast feedback** on what matters.

## Common mistakes

- **Automating everything through the UI** (the "ice cream cone" anti-pattern).
- **Measuring success by number of tests** instead of feedback value.
- **Ignoring flaky tests** until nobody trusts the suite.
- **Treating test code as second-class** (no reviews, duplication).
- **Expecting automation to replace exploratory testing.**

## Try it

A team has 400 Selenium UI tests that take 3 hours and fail randomly about 10% of the time, and 50 unit tests. What would you recommend?

Possible answer: invert the shape: identify which UI tests check business logic that could be tested at unit or API level and move them down (fast, stable), keep a small set of UI tests for critical user journeys, quarantine and fix flaky tests (or delete low-value ones), run the fast layers on every commit and the remaining UI tests in parallel on merge or nightly, and track suite duration and flakiness as metrics.

## Summary

- Test automation gives fast, repeatable feedback, regression safety and living documentation; it complements human exploratory testing.
- The test pyramid favours many fast unit tests, fewer integration tests and few end-to-end tests.
- Automation has real costs; aim for trusted, fast feedback, not maximum test counts.

## Key terms

- **Automated test:** A check run by software that reports pass or fail.
- **Regression:** Something that used to work and broke after a change.
- **Test pyramid:** A model of how many tests to have at each level.
- **End-to-end test:** A test of a whole user journey through the real system.
- **Flaky test:** A test that passes and fails without code changes.
