---
title: Testing your functions
module: 4
position: 3
minutes: 25
objectives:
  - Check that a function works with assert statements
  - Choose test cases, including edge cases
  - Read a failing test and use it to find the bug
skills: [testing-basics, python-functions]
sources:
  - title: "Python docs: The assert statement"
    url: https://docs.python.org/3/reference/simple_stmts.html#the-assert-statement
  - title: "Python docs: calendar.isleap"
    url: https://docs.python.org/3/library/calendar.html#calendar.isleap
---

## Why this matters

"It worked when I tried it once" isn't the same as "it works". Professional developers write small programs that **check their code automatically**, called **tests**. A test takes seconds to run, catches mistakes before users do, and lets you change code without fear: if you break something, a test fails and tells you.

## assert

`assert` checks that something is true. If it is, nothing happens. If it isn't, Python stops with an `AssertionError`:

```python
assert 2 + 2 == 4        # passes silently
assert len("cat") == 3   # passes silently
print("All good")
```

```python
assert 2 + 2 == 5, "maths is broken"
```

```text
Traceback (most recent call last):
  File "/home/anna/check.py", line 1, in <module>
    assert 2 + 2 == 5, "maths is broken"
           ^^^^^^^^^^
AssertionError: maths is broken
```

The text after the comma is an optional message shown when the check fails.

## Testing a function

Because functions **return** values, you can check them with `assert`: call the function with a known input and compare the result with the answer you expect.

```python
def celsius_to_fahrenheit(c):
    return c * 9 / 5 + 32

def test_celsius_to_fahrenheit():
    assert celsius_to_fahrenheit(0) == 32
    assert celsius_to_fahrenheit(100) == 212
    assert celsius_to_fahrenheit(-40) == -40
    print("celsius_to_fahrenheit: all tests passed")

test_celsius_to_fahrenheit()
```

Writing the checks in a function named `test_...` keeps them together, and it's the naming convention used by testing tools such as **pytest**, which you'll meet later.

## Choosing good test cases

Don't just test the obvious case. Test:

| Kind of case | Example for "is this year a leap year?" |
| --- | --- |
| **Typical** | 2024 (leap), 2023 (not leap) |
| **Edge cases**: boundaries and special rules | 1900 (divisible by 100: not leap), 2000 (divisible by 400: leap) |
| **Unusual inputs** your function should handle | 0, a very large year |

Edge cases are where most bugs hide: the first or last item, zero, an empty string, the exact boundary value.

## Example: catching a bug

The leap-year rule: a year is a leap year if it's divisible by 4, **except** years divisible by 100, **unless** they're also divisible by 400. Here's a first attempt that forgets the exceptions:

```python
def is_leap(year):
    return year % 4 == 0

def test_is_leap():
    assert is_leap(2024) is True
    assert is_leap(2023) is False
    assert is_leap(1900) is False, "1900 is not a leap year"
    assert is_leap(2000) is True
    print("is_leap: all tests passed")

test_is_leap()
```

The typical cases pass, but the edge case fails:

```text
AssertionError: 1900 is not a leap year
```

The failing test points straight at the missing rule. The corrected function:

```python
def is_leap(year):
    if year % 400 == 0:
        return True
    if year % 100 == 0:
        return False
    return year % 4 == 0

def test_is_leap():
    assert is_leap(2024) is True
    assert is_leap(2023) is False
    assert is_leap(1900) is False, "1900 is not a leap year"
    assert is_leap(2000) is True
    print("is_leap: all tests passed")

test_is_leap()
```

Now every test passes. Keep the tests: if someone changes `is_leap` later and breaks it, they'll know at once.

> [!NOTE]
> Comparing floats with `==` can fail because of tiny rounding errors (remember `0.1 + 0.2`). Compare rounded values instead, for example `assert round(average([1, 2]), 2) == 1.5`, or use `math.isclose()`.

## A testing habit

1. Before writing a function, write down 3–5 inputs and the results you expect, including edge cases.
2. Turn them into `assert` lines in a `test_...` function.
3. Write the function, run the tests, fix until they all pass.
4. When you find a bug later, first add a test that shows it, then fix it.

## Try it

Write `max_of_three(a, b, c)` without using `max()`, and a `test_max_of_three()` function with at least five asserts, including the cases where two or all three numbers are equal and where the numbers are negative.

## Summary

- `assert condition, "message"` stops the program with an `AssertionError` if the condition is false.
- Test functions by comparing their return values with expected results.
- Group checks in `test_...` functions.
- Always test edge cases: boundaries, zero, empty values, special rules.
- A failing test is useful: it tells you exactly which case is wrong.

## Key terms

- **Test:** Code that checks that other code gives the expected result.
- **assert:** A statement that raises an error if a condition is false.
- **Edge case:** An input at the boundary of what a function handles, where bugs often hide.
- **AssertionError:** The error raised when an assert fails.
