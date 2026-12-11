---
title: Test files, functions and classes
module: 4
position: 1
minutes: 25
objectives:
  - Apply pytest's rules for discovering test files, functions and classes
  - Lay out a project with a separate tests folder
  - Fix "No module named ..." errors with a pytest configuration file
  - Group related tests in classes
skills: [pytest-automation]
sources:
  - title: "pytest: Good integration practices (test discovery and layout)"
    url: https://docs.pytest.org/en/stable/explanation/goodpractices.html
  - title: "pytest: Configuration"
    url: https://docs.pytest.org/en/stable/reference/customize.html
  - title: "pytest API reference: configuration options (pythonpath, testpaths)"
    url: https://docs.pytest.org/en/stable/reference/reference.html#ini-options-ref
---

## Why this matters

As a project grows from one test file to dozens, you need to know exactly how pytest finds tests, where to put them, and how to stop the most common beginner problem: tests that pytest silently ignores, or can't import your code.

## The discovery rules

With no arguments, pytest starts in the current folder (the **rootdir**, or folders listed in `testpaths` if you configure them) and searches every subfolder. It collects:

- **Files** named `test_*.py` or `*_test.py`.
- **Functions** whose names start with `test`, outside classes.
- **Methods** whose names start with `test`, inside **classes** whose names start with `Test` and which have **no `__init__` method**.

Let's check the rules with a file full of edge cases, `test_names.py`:

```python
def test_addition():
    assert 1 + 1 == 2


def testSubtraction():
    assert 3 - 1 == 2


def check_multiplication():
    assert 2 * 3 == 6


class TestDivision:
    def test_whole(self):
        assert 6 / 3 == 2


class DivisionTests:
    def test_fraction(self):
        assert 1 / 2 == 0.5
```

In the same folder there's also a `tests.py` with one test function.

```text
$ pytest -v
...
collecting ... collected 3 items

test_names.py::test_addition PASSED                                      [ 33%]
test_names.py::testSubtraction PASSED                                    [ 66%]
test_names.py::TestDivision::test_whole PASSED                           [100%]

============================== 3 passed in 0.01s ===============================
```

What happened:

- `test_addition` and `testSubtraction` were collected: the rule is the prefix `test`, so the underscore is convention, not a requirement. (Stick to `test_` anyway; it's what everyone reads.)
- `check_multiplication` wasn't: it doesn't start with `test`.
- `TestDivision.test_whole` was collected; `DivisionTests` wasn't, because the class name doesn't start with `Test`.
- `tests.py` wasn't searched at all: it matches neither `test_*.py` nor `*_test.py`.

A test that isn't collected is **silently** skipped, so it can never fail. That's why you watch new tests fail once (lesson 1.2), and why `pytest --collect-only -q` (lesson 4.2) is useful: it lists exactly what pytest found.

## A project layout with a tests folder

Small exercises can keep code and tests side by side. Real projects keep tests in their own folder:

```text
myproject/
├── string_utils.py
└── tests/
    └── test_string_utils.py
```

`tests/test_string_utils.py`:

```python
from string_utils import reverse


def test_reverse_word():
    assert reverse("hello") == "olleh"


def test_reverse_empty():
    assert reverse("") == ""
```

Run `pytest` from `myproject/`, and you may get a surprise:

```text
$ pytest
...
collected 0 items / 1 error

==================================== ERRORS ====================================
_________________ ERROR collecting tests/test_string_utils.py __________________
ImportError while importing test module '/home/student/testing-course/myproject/tests/test_string_utils.py'.
...
tests/test_string_utils.py:1: in <module>
    from string_utils import reverse
E   ModuleNotFoundError: No module named 'string_utils'
```

By default, pytest adds the **test file's own folder** (`tests/`) to Python's import path, not the project folder, so `string_utils.py` one level up can't be found.

The cleanest fix is a small configuration file in the project folder. Create `myproject/pytest.ini`:

```ini
[pytest]
pythonpath = .
testpaths = tests
```

- `pythonpath = .` adds the project folder (where `pytest.ini` lives) to the import path.
- `testpaths = tests` tells pytest where to look when you run it with no arguments.

```text
$ pytest
...
rootdir: /home/student/testing-course/myproject
configfile: pytest.ini
testpaths: tests
collected 2 items

tests/test_string_utils.py ..                                            [100%]

============================== 2 passed in 0.01s ===============================
```

The header now shows the configuration file being used. Other fixes you'll see in projects: running `python -m pytest` (which adds the current folder to the path), or putting the same settings under `[tool.pytest.ini_options]` in a `pyproject.toml` file. Larger projects often use a `src/` layout and install their package in editable mode; the pytest documentation's "Good integration practices" page describes it.

Two more layout tips:

- Test file names should be **unique** across the project (two `test_utils.py` files in different folders can clash in pytest's default import mode).
- Leave `__init__.py` out of your `tests/` folder unless you know you need it.

## Grouping tests in classes

You can group related tests in a class. No base class or `__init__` is needed:

```python
from user import is_valid_password, is_valid_username


class TestUsername:
    def test_valid(self):
        assert is_valid_username("alice") is True

    def test_too_short(self):
        assert is_valid_username("al") is False

    def test_too_long(self):
        assert is_valid_username("a" * 21) is False


class TestPassword:
    def test_valid(self):
        assert is_valid_password("secret123") is True

    def test_too_short(self):
        assert is_valid_password("short") is False
```

```text
$ pytest -v
...
test_user.py::TestUsername::test_valid PASSED                            [ 20%]
test_user.py::TestUsername::test_too_short PASSED                        [ 40%]
test_user.py::TestUsername::test_too_long PASSED                         [ 60%]
test_user.py::TestPassword::test_valid PASSED                            [ 80%]
test_user.py::TestPassword::test_too_short PASSED                        [100%]
```

The class name becomes part of each test's ID (`TestUsername::test_valid`), so two methods can share a name like `test_valid`. You can also run one group: `pytest test_user.py::TestUsername` (lesson 4.2).

### Each test gets a fresh instance

pytest creates a **new object** of the class for every test method, so a value stored on `self` in one test is gone in the next:

```python
class TestCounter:
    def test_set_value(self):
        self.value = 1
        assert self.value == 1

    def test_value_is_gone(self):
        assert not hasattr(self, "value")
```

Both pass. This protects tests from each other. Don't try to pass data between tests through the class; use fixtures (lesson 4.3).

Classes are optional. Plain functions are perfectly good; use a class when it makes a long file easier to navigate.

## Common mistakes

- **`tests.py` or `mytests.py`.** Not collected. Use `test_something.py`.
- **A class not starting with `Test`,** or a test class with `__init__`: its tests are skipped (with `__init__`, pytest prints a warning).
- **`ModuleNotFoundError` with a `tests/` folder.** Add `pythonpath = .` to `pytest.ini`, or run `python -m pytest`.
- **Running pytest from the wrong folder.** Run it from the project root, where `pytest.ini` is.

## Try it

For each item, say whether pytest collects it by default:

1. `checkout_test.py`
2. `def testLogin():` in `test_login.py`
3. `class LoginTests:` with a method `test_ok`
4. `def test_login():` in `login_tests.py`

Possible answers:

1. Yes: it matches `*_test.py`.
2. Yes: the function name starts with `test`.
3. No: the class name must start with `Test`.
4. No: the file name matches neither pattern, so pytest never looks inside.

## Summary

- pytest collects `test_*.py` and `*_test.py` files, functions starting with `test`, and `test` methods in `Test` classes without `__init__`.
- Uncollected tests are silently ignored; check with `pytest --collect-only -q`.
- Keep tests in a `tests/` folder; add `pytest.ini` with `pythonpath = .` and `testpaths = tests`.
- Test classes group related tests; each test gets a fresh instance.

## Key terms

- **Test discovery (collection):** pytest's search for tests using naming rules.
- **rootdir:** The folder pytest treats as the project root, shown in the report header.
- **pytest.ini:** A configuration file for pytest in the project folder.
- **Import path (`sys.path`):** The list of folders Python searches when you `import` a module.
- **Test class:** A class starting with `Test` that groups test methods.
