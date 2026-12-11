---
title: Final check
module: 6
position: 3
minutes: 30
objectives:
  - Review the main ideas of the whole course
  - Read a complete, well-structured test suite
  - Show the course outcomes in a final quiz
skills: [testing-basics, pytest-automation, test-design, test-isolation-doubles, continuous-integration, exploratory-testing]
sources:
  - title: "pytest documentation"
    url: https://docs.pytest.org/en/stable/
  - title: "ISTQB Certified Tester Foundation Level (CTFL) v4.0"
    url: https://istqb.org/certifications/certified-tester-foundation-level-ctfl-v4-0/
  - title: "Martin Fowler: Test Pyramid"
    url: https://martinfowler.com/bliki/TestPyramid.html
---

## You've reached the end

You started by watching one `assert` pass and fail. Now you can design test cases that find bugs, automate them with pytest, keep them independent and fast, run them on every change, and find what automation misses. This lesson reviews the course, shows a complete small example, and then a final quiz checks that it has stuck. After that comes the capstone.

## Review: what you can now do

| Module | You can… |
| --- | --- |
| 1. Why test, and your first tests | Explain what testing can and can't prove, the seven principles and error/defect/failure; install pytest in a virtual environment; read pass, fail and error reports and tracebacks |
| 2. Testing functions | Test return values with the right comparison (`==`, `pytest.approx`, `is None`); read diffs; test exceptions with `pytest.raises` and `match`; test many inputs with `parametrize` and readable IDs |
| 3. Designing good tests | Choose cases with equivalence partitioning and boundary value analysis; keep one behaviour per test with clear names and assertions; work test-first with red, green, refactor |
| 4. Organising and running tests | Follow discovery rules; lay out a `tests/` folder with `pytest.ini`; select tests with node IDs, `-k`, `--lf`, `-x`; share setup and teardown with fixtures and `conftest.py` |
| 5. Isolation and test doubles | Remove hidden dependencies on files, dates, randomness and order; use `tmp_path`, `monkeypatch`, `capsys` and `Mock`; describe the test levels and the test pyramid; use markers |
| 6. Testing in a team | Measure statement and branch coverage; run tests in CI with GitHub Actions; explore with charters; write bug reports; protect fixes with regression tests |

## A complete example

A small to-do list, and a test suite that uses many of the course's ideas.

`todo.py`:

```python
class TodoList:
    def __init__(self):
        self.items = []

    def add(self, item):
        if not item.strip():
            raise ValueError("Item cannot be empty")
        self.items.append(item)

    def remove(self, item):
        if item not in self.items:
            raise ValueError("Item not found")
        self.items.remove(item)

    def count(self):
        return len(self.items)

    def clear(self):
        self.items = []
```

`test_todo.py`:

```python
import pytest

from todo import TodoList


@pytest.fixture
def todo():
    return TodoList()


def test_new_list_is_empty(todo):
    assert todo.count() == 0


def test_add_item(todo):
    todo.add("Buy milk")
    assert todo.count() == 1


@pytest.mark.parametrize("text", ["", "   "])
def test_add_blank_raises(todo, text):
    with pytest.raises(ValueError, match="cannot be empty"):
        todo.add(text)


def test_remove_item(todo):
    todo.add("Buy milk")
    todo.remove("Buy milk")
    assert todo.count() == 0


def test_remove_missing_raises(todo):
    with pytest.raises(ValueError, match="not found"):
        todo.remove("Not there")


def test_clear(todo):
    todo.add("A")
    todo.add("B")
    todo.clear()
    assert todo.count() == 0
```

```text
$ pytest -v
...
test_todo.py::test_new_list_is_empty PASSED                              [ 14%]
test_todo.py::test_add_item PASSED                                       [ 28%]
test_todo.py::test_add_blank_raises[] PASSED                             [ 42%]
test_todo.py::test_add_blank_raises[   ] PASSED                          [ 57%]
test_todo.py::test_remove_item PASSED                                    [ 71%]
test_todo.py::test_remove_missing_raises PASSED                          [ 85%]
test_todo.py::test_clear PASSED                                          [100%]

============================== 7 passed in 0.01s ===============================
```

What it shows:

- **A fixture** gives every test a fresh, empty list, so tests are independent and can run in any order.
- **One behaviour per test**, each with a name that explains a failure on its own.
- **Exceptions** checked with `pytest.raises` and a `match` on part of the message.
- **Parametrize** for the invalid partition "blank text": the empty string and spaces only. (Those IDs would be clearer with `pytest.param(..., id="spaces-only")`.)

What's still missing? Ask yourself, the way a tester would: what about adding the same item twice and removing it once? Very long text? Removing from an empty list after `clear()`? A good suite grows with every question like that.

## Five ideas to remember

1. **Testing finds bugs; it can't prove there are none.** Choose tests deliberately, guided by risk.
2. **Test at the boundaries.** Partitions and boundary values find the off-by-one errors that typical values miss.
3. **Every test must fail when the behaviour is wrong.** Watch new tests fail, compare with exact expected values, and work out expected values independently.
4. **Tests must be repeatable and independent.** Control files, time, randomness and services with `tmp_path`, injected values, fixtures and doubles.
5. **Automate the routine, explore the rest.** Many fast unit tests in CI on every change, fewer integration tests, and human exploration for the unexpected. Every bug found becomes a regression test.

## Habits of a careful tester

| Habit | Why |
| --- | --- |
| Read the requirement before writing tests, and ask about unclear boundaries | Ambiguities found early are the cheapest bugs to fix |
| Run the tests before and after every change | You know immediately what you broke |
| Name tests after behaviours | Failure summaries explain themselves |
| Keep the suite fast | Slow suites stop being run |
| Treat a red build as the top priority | A broken main branch blocks everyone |
| Write a failing test before fixing a bug | The fix is confirmed and the bug can't return unnoticed |

## Where to go next

Testing skills are used in every software role, and they lead directly to careers in **QA engineering**, **test automation** and **software development**. Natural next steps in this Academy: the continuous integration lessons in the Git course, and the planned courses on web APIs with Python and on containers with Docker, which make test environments repeatable. If you want a certification, the content of this course follows the ISTQB Foundation Level topics, so it's a good start for the CTFL exam.

## Summary

- You can design, automate, organise, isolate, measure and run tests, and explore and report what automation misses.
- The final quiz below covers all six modules; then build the capstone.

## Key terms

- **Test suite:** All the tests for a project, or a related group of them.
- **Test strategy:** A team's plan for what to test, at which levels, and how.
- **QA (quality assurance):** The activities that make sure software meets its quality standards, including testing.
