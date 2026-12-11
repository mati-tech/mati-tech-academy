---
title: Testing many inputs with parametrize
module: 2
position: 3
minutes: 25
objectives:
  - Run one test function with many sets of inputs
  - Read the test IDs pytest creates for each case
  - Give cases readable names with pytest.param and id
  - Combine parametrize with pytest.raises
skills: [pytest-automation, test-design]
sources:
  - title: "pytest: How to parametrize fixtures and test functions"
    url: https://docs.pytest.org/en/stable/how-to/parametrize.html
  - title: "pytest API reference: pytest.mark.parametrize and pytest.param"
    url: https://docs.pytest.org/en/stable/reference/reference.html#pytest-mark-parametrize
---

## Why this matters

You'll often want to check one behaviour with many inputs: an email validator with ten addresses, a price function at five ages. Copying the same test ten times works, but it's repetitive, and when the test needs to change you must change every copy. pytest's **parametrize** lets you write the test once and list the inputs as data.

## Basic parametrize

```python
import pytest


def add(a, b):
    return a + b


@pytest.mark.parametrize("a, b, expected", [
    (1, 2, 3),
    (-1, 1, 0),
    (0, 0, 0),
])
def test_add(a, b, expected):
    assert add(a, b) == expected
```

```text
$ pytest -v
...
test_add.py::test_add[1-2-3] PASSED                                      [ 33%]
test_add.py::test_add[-1-1-0] PASSED                                     [ 66%]
test_add.py::test_add[0-0-0] PASSED                                      [100%]

============================== 3 passed in 0.01s ===============================
```

How it works:

- The first argument, `"a, b, expected"`, names the parameters. The names must match the test function's arguments.
- The second argument is a list with one **tuple per case**. pytest calls the test once for each tuple, filling in the values in order.
- Each case is a **separate test** with its own result and its own ID in square brackets, such as `test_add[1-2-3]`. If one case fails, the others still run.

## A realistic example: finding a bug

Here is a simple email checker:

```python
def is_valid_email(email):
    if not isinstance(email, str):
        return False
    return "@" in email and "." in email.split("@")[-1]
```

And a parametrized test with five cases:

```python
import pytest

from email_check import is_valid_email


@pytest.mark.parametrize("email, expected", [
    ("user@example.com", True),
    ("user@example", False),
    ("userexample.com", False),
    ("", False),
    ("user@.com", False),
])
def test_is_valid_email(email, expected):
    assert is_valid_email(email) == expected
```

```text
$ pytest
...
test_email_check.py ....F                                                [100%]

=================================== FAILURES ===================================
_____________________ test_is_valid_email[user@.com-False] _____________________

email = 'user@.com', expected = False
...
>       assert is_valid_email(email) == expected
E       AssertionError: assert True == False
E        +  where True = is_valid_email('user@.com')
```

The test ID `[user@.com-False]` and the line `email = 'user@.com', expected = False` tell you exactly which case failed. The checker only looks for a dot somewhere after the `@`, so `user@.com` (an empty domain name before the dot) slips through. This is the point of testing many inputs: the bug only shows up for some of them.

A stricter version:

```python
def is_valid_email(email):
    if not isinstance(email, str) or email.count("@") != 1:
        return False
    local, domain = email.split("@")
    if not local or "." not in domain:
        return False
    return all(part for part in domain.split("."))
```

`domain.split(".")` breaks `example.com` into `["example", "com"]`; `all(part for part in ...)` checks that none of the parts is empty, which rejects `.com`, `example.` and `example..com`. Now all five cases pass. (Real email validation is much more complicated; a check like this is only a first filter.)

## Readable names with pytest.param

Automatic IDs are fine for short values but get unreadable for long ones. Wrap a case in `pytest.param` and give it an `id`:

```python
@pytest.mark.parametrize("email, expected", [
    pytest.param("user@example.com", True, id="valid"),
    pytest.param("user@example", False, id="no-dot-in-domain"),
    pytest.param("a@b@c.com", False, id="two-at-signs"),
])
def test_is_valid_email(email, expected):
    assert is_valid_email(email) == expected
```

```text
test_email_check.py::test_is_valid_email[valid] PASSED                   [ 33%]
test_email_check.py::test_is_valid_email[no-dot-in-domain] PASSED        [ 66%]
test_email_check.py::test_is_valid_email[two-at-signs] PASSED            [100%]
```

Good IDs describe **why** the case exists, which also documents the rules.

## Parametrize with exceptions

Valid and invalid inputs usually behave differently, so give them separate parametrized tests rather than mixing return values and exceptions in one:

```python
@pytest.mark.parametrize("amount", [0, -1, -500])
def test_non_positive_amount_is_refused(amount):
    with pytest.raises(ValueError):
        withdraw(1000, amount)
```

With one parameter, the list can hold plain values instead of tuples.

## Common mistakes

- **Names and values that don't match.** The names in the string must match the function's arguments, and each case must have one value per name. If not, pytest stops with an error before running any test, for example: `in "parametrize" the number of names (2) ... must be equal to the number of values (3)`.
- **Forgetting the tuples.** With several parameters, each case must be a tuple (or list) of values: `[(1, 2, 3), (4, 5, 9)]`. A flat list like `[1, 2, 3]` is wrong: pytest stops with an error while collecting the tests.
- **Putting logic in the test.** `if expected: ... else: ...` inside a parametrized test means it's really two tests. Split them.
- **Too many unrelated cases in one table.** One parametrized test should check one behaviour with many inputs.

## Try it

A function `grade(score)` returns `"A"` for 90–100, `"B"` for 75–89, `"C"` for 60–74 and `"F"` below 60. Write one parametrized test with at least six cases, including the scores where the grade changes.

Possible answer:

```python
import pytest

from grades import grade


@pytest.mark.parametrize("score, expected", [
    (100, "A"), (90, "A"),
    (89, "B"), (75, "B"),
    (74, "C"), (60, "C"),
    (59, "F"), (0, "F"),
])
def test_grade(score, expected):
    assert grade(score) == expected
```

Notice the choice of scores: every place where the grade changes is tested from both sides. That's boundary value analysis, the topic of lesson 3.1.

## Summary

- `@pytest.mark.parametrize("names", [cases])` runs one test function once per case, as separate tests.
- Each case gets an ID like `test_add[1-2-3]`; failures show which input caused them.
- Use `pytest.param(..., id="...")` to give cases meaningful names.
- Keep one behaviour per parametrized test; use separate tests for valid and invalid inputs.

## Key terms

- **Parametrize:** Running the same test function with different inputs.
- **Test case:** One set of inputs and the expected result.
- **Test ID:** The name pytest gives each test, such as `test_add[1-2-3]`.
- **pytest.param:** Wraps one case so you can give it an ID or other options.
