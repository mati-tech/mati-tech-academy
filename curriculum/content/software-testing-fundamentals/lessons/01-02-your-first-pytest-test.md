---
title: Your first pytest test
module: 1
position: 2
minutes: 25
objectives:
  - Install pytest in a virtual environment
  - Write a test file that pytest discovers
  - Run tests and read the pass and fail summary
  - Test a function from your own module
skills: [pytest-automation, testing-basics]
sources:
  - title: "pytest: Get started"
    url: https://docs.pytest.org/en/stable/getting-started.html
  - title: "Python Packaging User Guide: Install packages in a virtual environment using pip and venv"
    url: https://packaging.python.org/en/latest/guides/installing-using-pip-and-virtual-environments/
  - title: "pytest: How to write and report assertions in tests"
    url: https://docs.pytest.org/en/stable/how-to/assert.html
---

## Why this matters

You can't learn testing by reading about it. You need to run tests, watch them pass, break something on purpose and watch them fail. In this lesson you'll install **pytest**, the most widely used testing tool for Python, and write and run your first tests.

In the Python course you wrote `test_...` functions with `assert` and called them yourself. pytest does the boring part for you: it finds every test, runs it, and reports exactly what failed and why.

## Set up a project folder and a virtual environment

Create a folder for this course, for example `testing-course`, and open a terminal in it.

It's good practice to install tools for a project into a **virtual environment**: a private folder of Python packages for this project only, so different projects can't break each other. Create and activate one:

```bash
python -m venv .venv
```

Then activate it:

- **Windows (PowerShell or Command Prompt):** `.venv\Scripts\activate`
- **macOS and Linux:** `source .venv/bin/activate`

Your prompt now starts with `(.venv)`. Install pytest into it:

```bash
python -m pip install pytest
```

(On some systems the command is `python3` instead of `python`, and on Windows you can also use `py`.) Check that it worked:

```text
$ pytest --version
pytest 9.1.1
```

Your version may be newer; that's fine. pytest 9 needs Python 3.10 or newer. Each time you open a new terminal for this course, activate the environment again.

## Your first test file

pytest looks for test files whose names start with `test_` or end with `_test.py`, and inside them for functions whose names start with `test`. Create `test_math.py`:

```python
def test_addition():
    assert 2 + 3 == 5
```

That's a complete test. `assert` checks that the expression is true. If it is, the test passes; if not, the test fails.

## Run it

In the terminal, in the same folder, run `pytest`:

```text
$ pytest
============================= test session starts ==============================
platform linux -- Python 3.13.18, pytest-9.1.1, pluggy-1.6.0
rootdir: /home/student/testing-course/first-test
collected 1 item

test_math.py .                                                           [100%]

============================== 1 passed in 0.02s ===============================
```

Reading from the top:

- **platform:** your operating system and the versions of Python and pytest. Yours will differ (for example `win32` on Windows).
- **rootdir:** the folder pytest treats as the project's root.
- **collected 1 item:** pytest found one test.
- **`test_math.py .`:** each character after the file name is one test. A dot means **passed**.
- **The last line:** the summary, `1 passed`, and how long it took.

## Make it fail on purpose

A test you've never seen fail might not be checking anything. Change the expected value to something wrong:

```python
def test_addition():
    assert 2 + 3 == 6
```

```text
$ pytest
============================= test session starts ==============================
platform linux -- Python 3.13.18, pytest-9.1.1, pluggy-1.6.0
rootdir: /home/student/testing-course/first-test
collected 1 item

test_math.py F                                                           [100%]

=================================== FAILURES ===================================
________________________________ test_addition _________________________________

    def test_addition():
>       assert 2 + 3 == 6
E       assert (2 + 3) == 6

test_math.py:2: AssertionError
=========================== short test summary info ============================
FAILED test_math.py::test_addition - assert (2 + 3) == 6
============================== 1 failed in 0.01s ===============================
```

The `F` means **failed**. pytest then shows the failing test's code, marks the failing line with `>`, and explains it on the `E` line. The short summary at the end lists every failure in one line each. You'll learn to read reports in detail in the next lesson. Change the 6 back to 5 before you continue.

## Testing your own code

Tests are most useful when they check **your** functions. Create `calculator.py`:

```python
def multiply(a, b):
    return a * b
```

And `test_calculator.py` in the same folder:

```python
from calculator import multiply


def test_multiply_positive_numbers():
    assert multiply(3, 4) == 12


def test_multiply_by_zero():
    assert multiply(5, 0) == 0
```

```text
$ pytest
...
collected 2 items

test_calculator.py ..                                                    [100%]

============================== 2 passed in 0.01s ===============================
```

Two dots, two passes. Now break `multiply` the way a tired developer might:

```python
def multiply(a, b):
    return a + b
```

```text
$ pytest
...
test_calculator.py FF                                                    [100%]

=================================== FAILURES ===================================
________________________ test_multiply_positive_numbers ________________________

    def test_multiply_positive_numbers():
>       assert multiply(3, 4) == 12
E       assert 7 == 12
E        +  where 7 = multiply(3, 4)

test_calculator.py:5: AssertionError
____________________________ test_multiply_by_zero _____________________________

    def test_multiply_by_zero():
>       assert multiply(5, 0) == 0
E       assert 5 == 0
E        +  where 5 = multiply(5, 0)

test_calculator.py:9: AssertionError
=========================== short test summary info ============================
FAILED test_calculator.py::test_multiply_positive_numbers - assert 7 == 12
FAILED test_calculator.py::test_multiply_by_zero - assert 5 == 0
============================== 2 failed in 0.02s ===============================
```

Look at the `+  where 7 = multiply(3, 4)` line. pytest rewrites your `assert` statements so that, when they fail, it can show the values of the parts: here, that the 7 came from calling `multiply(3, 4)`. This is called **assertion introspection**, and it's why plain `assert` is all you need in pytest.

This is the feedback loop that makes testing valuable: change code, run the tests, know within seconds whether you broke something. Fix `multiply` again before moving on.

## When pytest finds nothing

If you run `pytest` in a folder with no test files, it doesn't crash:

```text
$ pytest
...
collected 0 items

============================ no tests ran in 0.01s =============================
```

"collected 0 items" almost always means you're in the wrong folder, or your files or functions aren't named `test_...`.

## Common mistakes

- **Wrong file name.** `testmath.py` and `math-tests.py` aren't collected. Use `test_math.py` (or `math_test.py`).
- **Wrong function name.** `check_addition()` isn't collected. Test functions must start with `test`.
- **Forgetting to activate the virtual environment.** If the terminal says `pytest: command not found` (or "not recognized"), activate `.venv` again, or run `python -m pytest`.
- **Naming your own file `pytest.py`.** Then `python -m pytest` runs your file instead of the real pytest. Name files after what they contain.

## Try it

1. Create `greetings.py` with `def greet(name): return f"Hello, {name}!"`.
2. Write `test_greetings.py` with one test checking `greet("Dina")`.
3. Run pytest and see it pass. Then change `greet` to forget the `!`, run again, and read the `E` lines.

A possible test:

```python
from greetings import greet


def test_greet():
    assert greet("Dina") == "Hello, Dina!"
```

With the `!` missing, pytest reports `AssertionError: assert 'Hello, Dina' == 'Hello, Dina!'` and shows the difference between the two strings.

## Summary

- Install pytest into a virtual environment with `python -m pip install pytest`.
- pytest collects files named `test_*.py` or `*_test.py`, and functions whose names start with `test`.
- Run `pytest` in your project folder: `.` means passed, `F` means failed, and the last line summarises.
- When an `assert` fails, pytest shows the failing line and the values involved.
- Always watch a new test fail once, so you know it really checks something.

## Key terms

- **pytest:** A popular Python tool that discovers, runs and reports tests.
- **Virtual environment:** A project-specific folder of installed Python packages.
- **Test collection:** pytest's search for test files and functions.
- **Assertion introspection:** pytest showing the values inside a failed `assert`.
