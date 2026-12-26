---
title: Test data and environments
module: 2
position: 2
minutes: 40
objectives:
  - Create test data with factories
  - Isolate tests from each other
  - Manage environments and dependencies
skills: [test-automation-frameworks]
sources:
  - title: "pytest documentation: Factories as fixtures"
    url: https://docs.pytest.org/en/stable/how-to/fixtures.html#factories-as-fixtures
  - title: "Testcontainers for Python"
    url: https://testcontainers-python.readthedocs.io/
  - title: "factory_boy documentation"
    url: https://factoryboy.readthedocs.io/
---

## Why this matters

Many test failures aren't about the code under test at all: a shared test database contains yesterday's orders, another test changed the same user, the test environment's payment sandbox is down, or the data needed for a scenario was deleted. **Test data management** and **isolation** decide whether a suite is deterministic and whether tests can run in parallel. Getting them right removes a whole class of flaky, confusing failures.

## Creating data: factories

Instead of large fixture files that every test depends on, use **factories**: functions that create valid objects with sensible defaults, overridden only where a test cares. Each test then shows the data that matters to it ("a customer with an expired card") and nothing else. Libraries such as factory_boy and Faker help; a plain function works well too.

## Isolation strategies

| Strategy | How | Trade-off |
|---|---|---|
| Fresh in-memory resources per test | New SQLite DB, fake service | Fastest; not identical to production |
| Transaction rollback per test | Begin a transaction in a fixture, roll back after | Fast with a real database; doesn't work if the code commits in separate connections |
| Unique data per test | Random IDs and emails, no cleanup needed | Works on shared environments; data accumulates |
| Disposable containers | Testcontainers starts real PostgreSQL, Redis, Kafka per run | Realistic; slower start-up |
| Ephemeral environments | A full environment per branch or PR | Most realistic; costly |

## Shared state versus isolation

The example runs the same tests twice against a "shared" database that keeps state between tests, in two different orders, then with a per-test fresh database and factories:

```python
import subprocess, sys, tempfile, textwrap
proj = tempfile.mkdtemp()
open(f"{proj}/conftest.py", "w").write(textwrap.dedent('''
    import sqlite3, itertools, pytest
    SHARED = sqlite3.connect(":memory:"); SHARED.execute("CREATE TABLE customers (email TEXT UNIQUE, tier TEXT)")
    @pytest.fixture
    def shared_db(): return SHARED                          # the anti-pattern: state survives between tests
    @pytest.fixture
    def db():
        c = sqlite3.connect(":memory:"); c.execute("CREATE TABLE customers (email TEXT UNIQUE, tier TEXT)")
        yield c; c.close()                                  # isolated: every test gets a fresh database
    _seq = itertools.count(1)
    @pytest.fixture
    def make_customer(db):
        def make(tier="standard", email=None):              # factory with defaults, overridable
            email = email or f"customer{next(_seq)}@test.example"
            db.execute("INSERT INTO customers VALUES (?, ?)", (email, tier)); return email
        return make
'''))
open(f"{proj}/test_shared.py", "w").write(textwrap.dedent('''
    def test_a_register(shared_db):
        shared_db.execute("INSERT INTO customers VALUES ('ana@test.example', 'standard')")
        assert shared_db.execute("SELECT COUNT(*) FROM customers").fetchone()[0] == 1
    def test_b_premium_count(shared_db):
        shared_db.execute("INSERT INTO customers VALUES ('vip@test.example', 'premium')")
        assert shared_db.execute("SELECT COUNT(*) FROM customers WHERE tier='premium'").fetchone()[0] == 1
        assert shared_db.execute("SELECT COUNT(*) FROM customers").fetchone()[0] == 2   # silently relies on test_a
'''))
open(f"{proj}/test_isolated.py", "w").write(textwrap.dedent('''
    def test_register(db, make_customer):
        make_customer()
        assert db.execute("SELECT COUNT(*) FROM customers").fetchone()[0] == 1
    def test_premium_count(db, make_customer):
        make_customer(tier="premium"); make_customer()
        assert db.execute("SELECT COUNT(*) FROM customers WHERE tier='premium'").fetchone()[0] == 1
'''))
def run(*tests):
    out = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *tests], cwd=proj, capture_output=True, text=True).stdout
    return out.strip().splitlines()[-1]
print("shared DB, order a then b:   ", run("test_shared.py::test_a_register", "test_shared.py::test_b_premium_count"))
print("shared DB, b alone:          ", run("test_shared.py::test_b_premium_count"))
print("isolated, normal order:      ", run("test_isolated.py"))
print("isolated, reversed order:    ", run("test_isolated.py::test_premium_count", "test_isolated.py::test_register"))
```

```text
shared DB, order a then b:    2 passed in 0.01s
shared DB, b alone:           1 failed in 0.01s
isolated, normal order:       2 passed in 0.00s
isolated, reversed order:     2 passed in 0.00s
```

The shared-database tests pass together but fail when `test_b` runs alone (as when a developer reruns one failing test, or a parallel runner splits them), because it silently depends on data created by `test_a`. The isolated tests pass in any order and alone, and each states the data it needs through the factory. That property is what makes parallel execution (lesson 5.1) safe.

## Environments and dependencies

- Keep **configuration** (base URLs, credentials) in environment variables or config files per environment; never hard-code them, and never commit real secrets.
- Replace unreliable or costly third parties with **sandboxes** (payment providers' test modes) or **fakes** in most tests (lesson 2.3), and keep a few tests against the real sandbox.
- Use **production-like** but **anonymised** data; never copy real personal data into test environments without a legal basis and masking.
- Control **time** (freeze or inject clocks) and **randomness** (seeds) so date-dependent logic is testable.

## Common mistakes

- **Tests relying on data created by other tests.**
- **Huge shared seed datasets** nobody understands.
- **Hard-coded dates** that start failing next year.
- **Real customer data** in test environments.
- **Cleaning up only on success**, leaving data after failures (use fixtures with teardown).

## Try it

A test checks "orders older than 30 days are archived" and passes on some days but fails on others. What's likely wrong and how do you fix it?

Possible answer: the test probably creates orders with dates relative to the real current time, or hard-codes dates that cross the 30-day boundary depending on when it runs (or on time zones). Fix by injecting a clock (or freezing time) and creating orders at exact offsets from that fixed "now" (29 days, 30 days, 31 days), testing the boundary explicitly in a known time zone.

## Summary

- Factories create minimal, valid test data with defaults that tests override where it matters.
- Isolation (fresh resources, rollbacks, unique data, containers) makes tests deterministic and parallel-safe.
- Manage configuration, third parties, data privacy, time and randomness deliberately per environment.

## Key terms

- **Test data factory:** A function creating valid test objects with defaults.
- **Test isolation:** Tests not affecting each other's state.
- **Transaction rollback:** Undoing a test's database changes after it runs.
- **Testcontainers:** A library starting real services in containers for tests.
- **Data masking:** Hiding or replacing sensitive data in non-production environments.
