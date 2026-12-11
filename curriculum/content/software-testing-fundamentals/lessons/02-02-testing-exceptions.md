---
title: Testing exceptions
module: 2
position: 2
minutes: 25
objectives:
  - Explain why some behaviour should raise an exception
  - Test exceptions with pytest.raises
  - Check the message with match, and inspect the exception
  - Recognise "DID NOT RAISE" and wrong-exception failures
skills: [pytest-automation]
sources:
  - title: "pytest: How to write and report assertions in tests (assertions about expected exceptions)"
    url: https://docs.pytest.org/en/stable/how-to/assert.html
  - title: "Python docs: Built-in exceptions"
    url: https://docs.python.org/3/library/exceptions.html
  - title: "Python docs: re (regular expressions)"
    url: https://docs.python.org/3/library/re.html
---

## Why this matters

Good code refuses bad input clearly. A function that parses a date should raise `ValueError` for "31 February"; a withdrawal should refuse to go below zero; a function that reads a settings file should raise `FileNotFoundError` if it's missing. Raising the right exception **is** the correct behaviour in those cases, so it needs testing just like a return value. Many serious bugs live exactly here: code that silently accepts invalid input.

## The problem with plain assert

`safe_divide.py`:

```python
def safe_divide(a, b):
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b
```

A test written the usual way:

```python
from safe_divide import safe_divide


def test_divide_by_zero():
    assert safe_divide(10, 0) == 0
```

```text
E           ValueError: Cannot divide by zero

safe_divide.py:3: ValueError
=========================== short test summary info ============================
FAILED test_safe_divide.py::test_divide_by_zero - ValueError: Cannot divide b...
```

The code behaved **exactly as designed**, but the test fails, because the exception escaped from the test. We need a way to say "this call should raise".

## pytest.raises

`pytest.raises` is used with `with`. The test passes if the code inside the block raises the given exception, and fails otherwise:

```python
import pytest

from safe_divide import safe_divide


def test_divide_by_zero_raises():
    with pytest.raises(ValueError):
        safe_divide(10, 0)


def test_divide_by_zero_message():
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        safe_divide(10, 0)


def test_error_details():
    with pytest.raises(ValueError) as excinfo:
        safe_divide(1, 0)
    assert str(excinfo.value) == "Cannot divide by zero"
```

```text
$ pytest -v
...
test_safe_divide.py::test_divide_by_zero_raises PASSED                   [ 33%]
test_safe_divide.py::test_divide_by_zero_message PASSED                  [ 66%]
test_safe_divide.py::test_error_details PASSED                           [100%]

============================== 3 passed in 0.01s ===============================
```

(`-v` means verbose: one line per test, with its name.)

Three ways to be more or less strict:

- **`pytest.raises(ValueError)`** checks only the exception type. It also accepts subclasses of `ValueError`.
- **`match="..."`** also checks the message. It's a **regular expression** searched for in the message (with `re.search`), so a part of the message is enough. Characters such as `.`, `(`, `?` and `*` have special meanings in regular expressions; to match them literally, use `match=re.escape("Total (incl. tax)")`.
- **`as excinfo`** gives you the exception afterwards. `excinfo.value` is the exception object and `excinfo.type` its class, so you can assert anything about it.

## When the test should fail, it does

A test for exceptions is only useful if it fails when the behaviour is wrong. There are three ways it can.

**The code raises nothing.** Someone "simplifies" the function to return 0 for division by zero:

```text
>       with pytest.raises(ValueError):
             ^^^^^^^^^^^^^^^^^^^^^^^^^
E       Failed: DID NOT RAISE ValueError
```

**DID NOT RAISE** means the code inside the block finished normally. Either the code is wrong, or your input doesn't trigger the error.

**The code raises a different exception.** If the function raises `ZeroDivisionError` instead, `pytest.raises(ValueError)` doesn't catch it. The unexpected exception escapes and fails the test with a normal traceback:

```text
    def test_divide_by_zero_raises():
        with pytest.raises(ValueError):
>           safe_divide(10, 0)
...
E           ZeroDivisionError: Cannot divide by zero

safe_divide.py:3: ZeroDivisionError
```

**The message doesn't match.** `match` is case-sensitive:

```text
>       with pytest.raises(ValueError, match="cannot divide by zero"):
...
E       AssertionError: Regex pattern did not match.
E         Expected regex: 'cannot divide by zero'
E         Actual message: 'Cannot divide by zero'
```

## Keep the with block small

Put **only** the call that should raise inside `pytest.raises`. Anything else inside the block could raise the same exception for a different reason, and the test would pass by accident:

```python
# Risky: if load_settings() raises ValueError, the test passes anyway
with pytest.raises(ValueError):
    settings = load_settings("settings.ini")
    validate(settings)

# Better: only the call under test is inside
settings = load_settings("settings.ini")
with pytest.raises(ValueError):
    validate(settings)
```

## Common mistakes

- **Calling `pytest.raises(ValueError)` without `with`.** That doesn't check anything. Use `with pytest.raises(ValueError):` and put the call inside.
- **Using a broad type like `Exception`.** `pytest.raises(Exception)` passes for almost any crash, including a typo that raises `NameError`. Expect the specific exception.
- **Testing with try/except by hand.** `try: f() except ValueError: pass` passes even if nothing is raised. `pytest.raises` is shorter and correct.
- **Forgetting that `match` is a regular expression.** Escape special characters with `re.escape`.

## Try it

`withdraw(balance, amount)` should return the new balance, raise `ValueError` with "positive" in the message if `amount` is zero or less, and raise `ValueError` with "insufficient" in the message if `amount` is more than `balance`. Write three tests.

Possible answer:

```python
import pytest

from bank import withdraw


def test_withdraw_reduces_balance():
    assert withdraw(1000, 300) == 700


def test_withdraw_zero_is_refused():
    with pytest.raises(ValueError, match="positive"):
        withdraw(1000, 0)


def test_withdraw_more_than_balance_is_refused():
    with pytest.raises(ValueError, match="insufficient"):
        withdraw(1000, 1001)
```

Notice the test values: 0 (the edge of "zero or less") and 1001 (just over the balance). Lesson 3.1 explains why values at the edges are the best ones to test.

## Summary

- When raising an exception is the correct behaviour, test it with `with pytest.raises(SomeError):`.
- `match` checks the message with a regular-expression search; `as excinfo` lets you inspect the exception.
- A missing exception fails with **DID NOT RAISE**; a different exception escapes and fails the test; a wrong message fails the match.
- Keep only the call under test inside the `with` block, and expect a specific exception type.

## Key terms

- **Exception:** An object Python raises to signal an error, such as `ValueError` or `FileNotFoundError`.
- **pytest.raises:** A context manager that passes only if the code inside raises the expected exception.
- **Context manager:** An object used with `with` that runs code before and after a block.
- **Regular expression:** A pattern language for searching text, used by `match`.
- **excinfo:** The object `pytest.raises` gives you, with the exception's type and value.
