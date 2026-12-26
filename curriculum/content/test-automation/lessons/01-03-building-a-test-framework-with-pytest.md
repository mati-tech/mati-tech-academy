---
title: Building a test framework with pytest
module: 1
position: 3
minutes: 40
objectives:
  - Structure a test project
  - Use fixtures and parametrisation
  - Keep tests readable and fast
skills: [test-automation-frameworks]
sources:
  - title: "pytest documentation: How to use fixtures"
    url: https://docs.pytest.org/en/stable/how-to/fixtures.html
  - title: "pytest documentation: Parametrizing tests"
    url: https://docs.pytest.org/en/stable/how-to/parametrize.html
  - title: "pytest documentation: Good integration practices"
    url: https://docs.pytest.org/en/stable/explanation/goodpractices.html
---

## Why this matters

A test framework is the structure that makes hundreds of tests easy to write, read, run selectively and maintain. **pytest** is the most widely used Python test framework because tests are plain functions with plain `assert`, and its **fixtures** handle setup and teardown cleanly. Good structure means a new team member can add a test in minutes, a failing test explains itself, and the suite stays fast as it grows.

## Building blocks

- **Test discovery**: files `test_*.py`, functions `test_*`; organise by feature (`tests/api/test_orders.py`) or by level (`tests/unit`, `tests/api`, `tests/e2e`).
- **Fixtures**: functions decorated with `@pytest.fixture` that provide what tests need (a database, a client, test data); tests request them by parameter name. **Scopes** (`function`, `module`, `session`) control how often they're created; `yield` runs teardown after the test.
- **conftest.py**: fixtures shared by all tests in a folder.
- **Parametrisation**: `@pytest.mark.parametrize` runs one test with many inputs, each reported separately.
- **Markers**: tag tests (`@pytest.mark.slow`, `@pytest.mark.api`) and select them with `-m`.
- **Plugins**: pytest-xdist (parallel), pytest-cov (coverage), pytest-rerunfailures (use sparingly), pytest-playwright.

## A small framework

The example builds a test project for an order service: a shared fixture in `conftest.py` with teardown, parametrised tests with readable IDs, a marker for slow tests, then runs the whole suite and only the fast tests:

```python
import subprocess, sys, tempfile, textwrap, os
proj = tempfile.mkdtemp(); os.makedirs(f"{proj}/tests")
open(f"{proj}/orders.py", "w").write(textwrap.dedent('''
    class OrderService:
        def __init__(self): self.orders = {}
        def create(self, customer, items):
            if not items: raise ValueError("an order needs at least one item")
            oid = len(self.orders) + 1
            self.orders[oid] = {"customer": customer, "items": items, "status": "new"}
            return oid
        def total(self, oid, vat=0.2):
            return round(sum(q * p for q, p in self.orders[oid]["items"]) * (1 + vat), 2)
        def cancel(self, oid):
            if self.orders[oid]["status"] == "shipped": raise RuntimeError("cannot cancel a shipped order")
            self.orders[oid]["status"] = "cancelled"
'''))
open(f"{proj}/pytest.ini", "w").write("[pytest]\nmarkers =\n    slow: long-running tests\ntestpaths = tests\npythonpath = .\n")
open(f"{proj}/tests/conftest.py", "w").write(textwrap.dedent('''
    import pytest
    from orders import OrderService
    @pytest.fixture
    def service():
        s = OrderService()
        yield s
        s.orders.clear()                       # teardown runs after each test
    @pytest.fixture
    def new_order(service):                     # fixtures can use other fixtures
        return service.create("ana", [(2, 10.0), (1, 5.5)])
'''))
open(f"{proj}/tests/test_orders.py", "w").write(textwrap.dedent('''
    import pytest
    def test_total_includes_vat(service, new_order):
        assert service.total(new_order) == 30.6
    @pytest.mark.parametrize("items,vat,expected", [
        pytest.param([(1, 100.0)], 0.2, 120.0, id="standard-vat"),
        pytest.param([(1, 100.0)], 0.0, 100.0, id="zero-vat"),
        pytest.param([(3, 0.1)], 0.2, 0.36, id="rounding"),
    ])
    def test_totals(service, items, vat, expected):
        assert service.total(service.create("ben", items), vat=vat) == expected
    def test_empty_order_rejected(service):
        with pytest.raises(ValueError, match="at least one item"):
            service.create("ana", [])
    def test_cannot_cancel_shipped(service, new_order):
        service.orders[new_order]["status"] = "shipped"
        with pytest.raises(RuntimeError):
            service.cancel(new_order)
    @pytest.mark.slow
    def test_many_orders(service):
        ids = [service.create(f"c{i}", [(1, 1.0)]) for i in range(10000)]
        assert len(set(ids)) == 10000
'''))
run = lambda *a: subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", *a], cwd=proj, capture_output=True, text=True).stdout
out = run("-v")
print("\n".join(l for l in out.splitlines() if "::" in l or " passed" in l or " failed" in l))
print("fast tests only:", run("-q", "-m", "not slow").strip().splitlines()[-1])
```

```text
tests/test_orders.py::test_total_includes_vat PASSED                     [ 14%]
tests/test_orders.py::test_totals[standard-vat] PASSED                   [ 28%]
tests/test_orders.py::test_totals[zero-vat] PASSED                       [ 42%]
tests/test_orders.py::test_totals[rounding] PASSED                       [ 57%]
tests/test_orders.py::test_empty_order_rejected PASSED                   [ 71%]
tests/test_orders.py::test_cannot_cancel_shipped PASSED                  [ 85%]
tests/test_orders.py::test_many_orders PASSED                            [100%]
============================== 7 passed in 0.02s ===============================
fast tests only: 6 passed, 1 deselected in 0.01s
```

Each parametrised case appears with a readable ID, so a failure report says "rounding" rather than "test_totals[2]". The fixtures keep tests short and independent: every test gets a fresh service. `-m "not slow"` runs only the quick tests, ideal for a pre-commit check, while CI runs everything.

## Keeping tests readable and fast

- One behaviour per test, named for what it checks (`test_cannot_cancel_shipped`).
- **Arrange, act, assert** structure; no logic (loops, ifs) in test bodies beyond the minimum.
- Helpful failure messages: pytest's assertion rewriting shows values; add context when it helps.
- No hidden dependencies between tests (order shouldn't matter; pytest-randomly can check).
- Push expensive setup into wider-scoped fixtures, carefully, and parallelise with pytest-xdist.

## Common mistakes

- **Copy-pasted setup** instead of fixtures.
- **Tests depending on each other's order or state.**
- **Over-scoped fixtures** sharing mutable state between tests.
- **Vague names** like `test_1`, `test_order_ok`.
- **Assertions hidden in helpers** that make failures hard to read.

## Try it

A test file has 30 tests that each start with ten identical lines creating a user, logging in and creating a cart. How would you refactor it with pytest?

Possible answer: move the setup into fixtures in `conftest.py`: a `user` fixture, a `logged_in_client` fixture that requests `user`, and a `cart` fixture that requests `logged_in_client`, each with teardown via `yield` if needed. Tests then request only what they need (`def test_add_item(cart): ...`). Use factory fixtures (returning a function) when tests need variations, and parametrise tests that differ only in data.

## Summary

- pytest tests are plain functions with assert; discovery, fixtures, conftest.py, parametrisation and markers structure a suite.
- Fixtures provide setup and teardown, compose with each other and have scopes.
- Readable, independent, fast tests come from one behaviour per test, clear names, parametrised data and selective runs.

## Key terms

- **Fixture:** A reusable function providing test setup and teardown.
- **conftest.py:** A file sharing fixtures across a folder of tests.
- **Parametrisation:** Running one test function with several input sets.
- **Marker:** A label used to select or configure tests.
- **Arrange-act-assert:** A structure for clear tests.
