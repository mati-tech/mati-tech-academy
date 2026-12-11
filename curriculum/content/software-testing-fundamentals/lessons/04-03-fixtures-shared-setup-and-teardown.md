---
title: "Fixtures: shared setup and teardown"
module: 4
position: 3
minutes: 30
objectives:
  - Write fixtures and request them by name
  - Clean up after tests with yield fixtures
  - Share fixtures across files with conftest.py
  - Choose a fixture scope, and know when not to widen it
skills: [pytest-automation, test-isolation-doubles]
sources:
  - title: "pytest: How to use fixtures"
    url: https://docs.pytest.org/en/stable/how-to/fixtures.html
  - title: "pytest: About fixtures"
    url: https://docs.pytest.org/en/stable/explanation/fixtures.html
---

## Why this matters

Many tests need the same preparation: a cart with two items, a user, a temporary database. Copying that setup into every test makes tests long, and when the setup changes you must edit every copy. Some setup also needs **cleanup** afterwards (closing a connection, deleting a file), and cleanup written at the end of a test never runs if the test fails halfway. pytest's **fixtures** solve both problems, and they're one of the main reasons people choose pytest.

## A simple fixture

A fixture is a function marked with `@pytest.fixture`. A test **requests** it by naming it as a parameter; pytest calls the fixture and passes in what it returns:

```python
import pytest


@pytest.fixture
def sample_user():
    return {"name": "Alice", "roles": ["reader"]}


def test_name(sample_user):
    assert sample_user["name"] == "Alice"


def test_add_role(sample_user):
    sample_user["roles"].append("editor")
    assert sample_user["roles"] == ["reader", "editor"]


def test_roles_are_fresh(sample_user):
    assert sample_user["roles"] == ["reader"]
```

```text
$ pytest -v
...
test_fixture.py::test_name PASSED                                        [ 33%]
test_fixture.py::test_add_role PASSED                                    [ 66%]
test_fixture.py::test_roles_are_fresh PASSED                             [100%]
```

Look at the last test. `test_add_role` changed the user's roles, yet `test_roles_are_fresh` still sees `["reader"]`. By default a fixture runs **once for each test** that requests it, so every test gets a fresh object. Tests can't leak changes into each other. Remember the `make_cart()` helper from lesson 3.2: a fixture does the same job, and pytest calls it for you.

A test can request several fixtures, and fixtures can request other fixtures, the same way: by naming them as parameters.

## Cleanup with yield

When setup needs cleanup, use `yield` instead of `return`. Code before `yield` is the setup, the yielded value goes to the test, and code after `yield` is the **teardown**, run after the test finishes:

```python
import pytest


@pytest.fixture
def connection():
    print("\nopen connection")
    conn = {"open": True}
    yield conn
    conn["open"] = False
    print("close connection")


def test_passes(connection):
    assert connection["open"]


def test_fails(connection):
    assert connection["open"] is False
```

Run it with `-s` so you can see the `print` output:

```text
$ pytest -s -q

open connection
.close connection

open connection
Fclose connection

=================================== FAILURES ===================================
__________________________________ test_fails __________________________________

connection = {'open': True}

    def test_fails(connection):
>       assert connection["open"] is False
E       assert True is False
...
1 failed, 1 passed in 0.01s
```

"close connection" is printed after the passing test **and** after the failing one. Teardown in a yield fixture runs whether the test passes or fails. That's the big advantage over cleanup code at the end of a test, which a failing assert would skip.

## Sharing fixtures with conftest.py

Fixtures defined in a test file are available only in that file. To share them, put them in a file called **`conftest.py`**. pytest loads it automatically, and its fixtures are available to every test in that folder and its subfolders. You never import from `conftest.py`.

```text
library-project/
├── library.py
├── conftest.py
├── test_add.py
└── test_count.py
```

`conftest.py`:

```python
import pytest

from library import Library


@pytest.fixture
def library():
    lib = Library()
    lib.add_book("Dune", "Frank Herbert")
    lib.add_book("Emma", "Jane Austen")
    return lib
```

`test_count.py`:

```python
def test_count(library):
    assert library.count() == 2
```

`test_add.py`:

```python
def test_add_book(library):
    library.add_book("Ulysses", "James Joyce")
    assert library.count() == 3
```

```text
$ pytest -q
..                                                                       [100%]
2 passed in 0.01s
```

To see which fixtures a test uses and where they're defined:

```text
$ pytest --fixtures-per-test -q test_count.py

------------------------- fixtures used by test_count --------------------------
------------------------------ (test_count.py:2) -------------------------------
library -- conftest.py:7
    no docstring available
```

(Add a docstring to a fixture and it appears here, which helps your teammates.)

## Fixture scope

By default a fixture's **scope** is `"function"`: it runs once per test. You can make it run less often:

| Scope | Created once per |
| --- | --- |
| `"function"` (default) | test |
| `"class"` | test class |
| `"module"` | test file |
| `"package"` | package (folder with `__init__.py`) |
| `"session"` | whole pytest run |

```python
@pytest.fixture(scope="module")
def expensive_resource():
    ...
```

Wider scopes save time when setup is slow, such as starting a database server. But a wider scope means tests **share** the same object, so one test's changes are visible to the next, which is exactly the leaking you saw fixtures prevent. Use a wider scope only for things tests don't change (or that are reset between tests), and keep the default otherwise.

## Built-in fixtures

pytest comes with many fixtures ready to use. You'll meet these in the next lessons:

| Fixture | Gives you |
| --- | --- |
| `tmp_path` | A fresh temporary folder for each test (lesson 5.1) |
| `monkeypatch` | Temporary replacement of functions, attributes and environment variables (lesson 5.2) |
| `capsys` | The text a test printed (lesson 5.2) |

Run `pytest --fixtures` to list every fixture available in your project.

## Common mistakes

- **Calling a fixture directly** (`sample_user()` inside a test). Request it as a parameter instead; pytest raises an error if you call a fixture function yourself.
- **Forgetting `@pytest.fixture`.** Then the name isn't a fixture, and pytest reports `fixture 'sample_user' not found`.
- **Cleanup with `return`.** Code after `return` never runs; use `yield`.
- **Importing from `conftest.py`.** Not needed; pytest finds its fixtures automatically.
- **Widening scope to share data between tests.** That creates hidden dependencies. Tests should not rely on each other.

## Try it

Write a fixture `empty_cart` and a fixture `full_cart` that uses `empty_cart` and adds two items. Then write one test using each.

Possible answer, using the `Cart` from lesson 3.2:

```python
import pytest

from cart import Cart


@pytest.fixture
def empty_cart():
    return Cart()


@pytest.fixture
def full_cart(empty_cart):
    empty_cart.add("apple", 100)
    empty_cart.add("bread", 60)
    return empty_cart


def test_empty_cart_total_is_zero(empty_cart):
    assert empty_cart.total() == 0


def test_full_cart_total(full_cart):
    assert full_cart.total() == 160
```

## Summary

- A fixture is a function marked `@pytest.fixture`; tests request it by naming it as a parameter.
- Function-scoped fixtures (the default) give each test a fresh object, keeping tests independent.
- Use `yield` for setup plus teardown; teardown runs even when the test fails.
- Put shared fixtures in `conftest.py`; they're available to all tests in that folder and below.
- Widen scope only for expensive setup that tests don't change.

## Key terms

- **Fixture:** A function that provides setup (and optionally teardown) for tests.
- **Teardown:** Cleanup code that runs after a test.
- **conftest.py:** A file whose fixtures are shared automatically with tests in its folder and subfolders.
- **Fixture scope:** How often a fixture is created: per test, class, module, package or session.
- **Built-in fixture:** A fixture provided by pytest itself, such as `tmp_path`.
