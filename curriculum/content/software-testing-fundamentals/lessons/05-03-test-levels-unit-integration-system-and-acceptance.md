---
title: "Test levels: unit, integration, system and acceptance"
module: 5
position: 3
minutes: 25
objectives:
  - Describe the five test levels in the ISTQB syllabus
  - Explain the test pyramid and why most tests should be small and fast
  - Tell functional and non-functional testing apart
  - Separate slow integration tests from unit tests with pytest markers
skills: [test-design, pytest-automation]
sources:
  - title: "ISTQB Certified Tester Foundation Level (CTFL) v4.0: test levels and test types"
    url: https://istqb.org/certifications/certified-tester-foundation-level-ctfl-v4-0/
  - title: "Martin Fowler: Test Pyramid"
    url: https://martinfowler.com/bliki/TestPyramid.html
  - title: "pytest: How to mark test functions with attributes"
    url: https://docs.pytest.org/en/stable/how-to/mark.html
  - title: "Python docs: sqlite3"
    url: https://docs.python.org/3/library/sqlite3.html
---

## Why this matters

Everything you've tested so far was a single function or class, in isolation. But a program can have perfectly tested functions and still fail: the database rejects the query, two services disagree about a date format, or the whole thing works but isn't what the customer asked for. Different problems show up at different **test levels**, and a good test strategy uses all of them in sensible proportions.

## The test levels

The ISTQB Foundation syllabus (v4.0) names five test levels. Each looks at a bigger piece of the system:

| Level | What's tested | Typical example | Usually done by |
| --- | --- | --- | --- |
| **Component testing** (unit testing) | One function, class or module, in isolation | `ticket_price(17) == 150` | Developers, automated |
| **Component integration testing** | Components working together | Saving a note through your code into a real database, then reading it back | Developers, automated |
| **System testing** | The whole system, end to end | Sign up, log in, buy a ticket and receive the email, through the real user interface | Testers, often partly automated |
| **System integration testing** | The system working with outside systems | Your shop with the real payment provider's test environment | Testers |
| **Acceptance testing** | Whether the system meets users' and business needs | The museum's staff try the ticket screens and confirm they can work with them | Users, customers, product owners |

Lower levels find problems in small pieces quickly and cheaply. Higher levels find problems that only appear when everything is connected, or that come from misunderstood requirements. The absence-of-defects fallacy (lesson 1.1) is exactly what acceptance testing guards against.

## Test types

Across all levels, you can test different **qualities**. The syllabus groups them into **test types**:

- **Functional testing:** what the system does. Correct prices, correct login behaviour.
- **Non-functional testing:** how well it does it: performance (is it fast enough under load?), security, usability, accessibility, reliability, compatibility.
- **Black-box testing:** tests designed from the requirements, without looking at the code (lesson 3.1).
- **White-box testing:** tests designed from the code's structure, such as making sure every branch runs (lesson 6.1, coverage).

Two more terms you'll hear constantly:

- **Confirmation testing:** checking that a fixed defect is really fixed.
- **Regression testing:** checking that a change didn't break something that used to work. Your automated suite, run on every change, is your regression test suite.

## The test pyramid

How many tests of each kind should you have? Mike Cohn's **test pyramid** (from his 2009 book *Succeeding with Agile*, and widely discussed by Martin Fowler) gives the rule of thumb:

```text
            /\
           /UI\          few end-to-end tests: slow, brittle, expensive
          /----\
         /service\       some integration tests
        /--------\
       /   unit   \      many unit tests: fast, precise, cheap
      /------------\
```

- **Many unit tests** at the bottom: they run in milliseconds and point exactly at the broken function.
- **Fewer integration tests** in the middle: slower, but they catch problems between parts.
- **Few end-to-end UI tests** at the top: they check the real user journey, but they're slow, break when a button moves, and when they fail they don't tell you which part is wrong.

The opposite shape, mostly slow UI tests and few unit tests, is sometimes called the "ice-cream cone", and teams with it usually wait a long time for unreliable results.

## Unit and integration tests in one project

Here's a small notes module with pure logic and database access, using SQLite, the small database built into Python:

```python
import sqlite3


def make_title(text):
    """Unit: pure logic, no database."""
    title = " ".join(text.split())
    return title[:40] if title else "Untitled"


def connect(path=":memory:"):
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, title TEXT NOT NULL)")
    return conn


def save_note(conn, text):
    cur = conn.execute("INSERT INTO notes (title) VALUES (?)", (make_title(text),))
    conn.commit()
    return cur.lastrowid


def list_titles(conn):
    return [row[0] for row in conn.execute("SELECT title FROM notes ORDER BY id")]
```

The tests: two unit tests of `make_title`, and an integration test that goes through the real database. `":memory:"` creates a fresh database in memory, so the test is still isolated and needs no cleanup beyond closing the connection.

```python
import pytest

from notes import connect, list_titles, make_title, save_note


def test_title_collapses_spaces():
    assert make_title("  buy   milk ") == "buy milk"


def test_empty_text_gets_default_title():
    assert make_title("   ") == "Untitled"


@pytest.fixture
def db():
    conn = connect()
    yield conn
    conn.close()


@pytest.mark.integration
def test_saved_notes_are_listed_in_order(db):
    save_note(db, "first  note")
    save_note(db, "")
    assert list_titles(db) == ["first note", "Untitled"]
```

## Markers: labelling and selecting tests

`@pytest.mark.integration` is a **marker**: a label you attach to a test. Register your markers in `pytest.ini`, so pytest knows them and typos are caught:

```ini
[pytest]
markers =
    integration: tests that use a real database
```

Then select tests by marker with `-m`:

```text
$ pytest -q -m "not integration"
..                                                                       [100%]
2 passed, 1 deselected in 0.01s
```

```text
$ pytest -q -m integration
.                                                                        [100%]
1 passed, 2 deselected in 0.01s
```

A common workflow: run the fast unit tests constantly while you work (`-m "not integration"`), and the full suite before committing and in CI. pytest also has built-in markers, such as `@pytest.mark.skip(reason="...")`, `@pytest.mark.skipif(condition, reason="...")` and `@pytest.mark.xfail` for a known bug that isn't fixed yet.

If you use a marker you haven't registered, pytest prints a `PytestUnknownMarkWarning`. Adding `--strict-markers` to your settings turns that warning into an error.

## Common mistakes

- **Only unit tests.** All the parts work alone, but nobody checked they work together.
- **Mostly end-to-end tests.** Slow, flaky, and hard to diagnose. Push each check down to the lowest level that can catch it.
- **Calling every test a "unit test".** A test that uses a real database or network is an integration test. Label it, so people know why it's slower.
- **Skipping acceptance.** Building the wrong thing perfectly is still failure.

## Try it

For each test, name the level:

1. A test checks that `format_phone("89161234567")` returns `"+7 916 123-45-67"`.
2. A test saves an order through the order module into a real test database and reads it back with the reporting module.
3. A tester buys a ticket on the staging website, using the payment provider's test cards, and checks the confirmation email.
4. The museum director uses the new booking site for a day and confirms it fits how the staff work.

Possible answers:

1. Component (unit) testing.
2. Component integration testing.
3. System testing, or system integration testing, since it involves the real payment provider's test system.
4. Acceptance testing.

## Summary

- The five ISTQB test levels: component (unit), component integration, system, system integration, acceptance.
- Test types: functional, non-functional, black-box, white-box; confirmation testing checks a fix, regression testing checks nothing else broke.
- The test pyramid: many fast unit tests, fewer integration tests, few end-to-end tests.
- Use markers (`@pytest.mark.integration`, registered in `pytest.ini`) and `-m` to select test groups.

## Key terms

- **Test level:** A group of testing activities focused on one size of the system, from component to acceptance.
- **Unit (component) test:** A test of one small piece of code in isolation.
- **Integration test:** A test of several parts working together, such as code and a database.
- **Acceptance testing:** Checking that the system meets users' and business needs.
- **Regression testing:** Re-running tests to check that changes didn't break existing behaviour.
- **Test pyramid:** The guideline to have many unit tests, fewer integration tests and few end-to-end tests.
- **Marker:** A label attached to tests with `@pytest.mark.name`, used to select or configure them.
