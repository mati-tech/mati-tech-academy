---
title: Testing return values
module: 2
position: 1
minutes: 25
objectives:
  - Follow the arrange, act, assert pattern
  - Test numbers, strings, booleans, lists and dictionaries
  - Compare floating-point numbers with pytest.approx
  - Read pytest's diffs for strings and dictionaries
skills: [pytest-automation, testing-basics]
sources:
  - title: "pytest: How to write and report assertions in tests"
    url: https://docs.pytest.org/en/stable/how-to/assert.html
  - title: "pytest API reference: pytest.approx"
    url: https://docs.pytest.org/en/stable/reference/reference.html#pytest-approx
  - title: "Python Tutorial: Floating-point arithmetic: issues and limitations"
    url: https://docs.python.org/3/tutorial/floatingpoint.html
---

## Why this matters

Most functions take some input and return a result: a price, a formatted name, a list of overdue invoices. Checking that result is the most common test you'll write. Doing it well means choosing the right comparison for each type of value, and knowing how to read pytest's report when the values differ.

## Arrange, act, assert

Most tests have the same three steps, often called **arrange, act, assert**:

```python
def test_order_total():
    order = [{"price": 250, "qty": 2}, {"price": 100, "qty": 1}]   # arrange: prepare the input
    total = order_total(order)                                      # act: call the code
    assert total == 600                                             # assert: check the result
```

Short tests can do all three in one line, `assert add(2, 3) == 5`, but as tests grow, keeping the steps visible makes them easy to read. Some people leave a blank line between the steps.

## A worked example: a temperature converter

`temperature.py`:

```python
def celsius_to_fahrenheit(celsius):
    return celsius * 9 / 5 + 32
```

`test_temperature.py`:

```python
from temperature import celsius_to_fahrenheit


def test_freezing_point():
    assert celsius_to_fahrenheit(0) == 32


def test_boiling_point():
    assert celsius_to_fahrenheit(100) == 212


def test_minus_forty_is_the_same_in_both():
    assert celsius_to_fahrenheit(-40) == -40


def test_body_temperature():
    assert celsius_to_fahrenheit(36.6) == 97.88
```

These are good tests: known reference points that anyone can check. But one fails:

```text
$ pytest
...
test_temperature.py ...F                                                 [100%]

=================================== FAILURES ===================================
____________________________ test_body_temperature _____________________________

    def test_body_temperature():
>       assert celsius_to_fahrenheit(36.6) == 97.88
E       assert 97.88000000000001 == 97.88
E        +  where 97.88000000000001 = celsius_to_fahrenheit(36.6)

test_temperature.py:17: AssertionError
```

The code isn't wrong. The problem is how computers store decimal fractions.

## Floating-point numbers: use pytest.approx

Computers store numbers like 0.1 in binary, and most decimal fractions can't be stored exactly, just as 1/3 can't be written exactly in decimal. Tiny rounding differences appear:

```text
$ python -c "print(0.1 + 0.2)"
0.30000000000000004
```

So never compare calculated `float` results with `==`. Use **`pytest.approx`**, which allows a tiny difference (by default, one millionth of the expected value):

```python
import pytest


def test_float_approx():
    assert 0.1 + 0.2 == pytest.approx(0.3)


def test_body_temperature():
    assert celsius_to_fahrenheit(36.6) == pytest.approx(97.88)
```

Both pass. For whole numbers (`int`) and for text, exact `==` is right.

**Money** is a special case. Many systems store amounts as whole kopecks or cents (`int`), or use Python's `decimal.Decimal`, precisely to avoid rounding surprises. If the code under test does that, compare exactly.

## Choosing the right comparison

| What you're checking | Assertion |
| --- | --- |
| A number or text, exactly | `assert result == 42`, `assert name == "Dina"` |
| A calculated float | `assert result == pytest.approx(3.14)` |
| `True` or `False` exactly | `assert is_valid(x) is True` |
| `None` | `assert result is None` |
| Not `None` | `assert result is not None` |
| Membership | `assert "admin" in roles` |
| A list (order matters) | `assert evens([1, 2, 3, 4]) == [2, 4]` |
| A dictionary (order doesn't matter) | `assert parse("a=1") == {"a": "1"}` |
| A type | `assert isinstance(result, dict)` |

Why `is True` rather than plain `assert result`? `assert result` passes for **any** "truthy" value: a non-empty string, the number 7, a list. If a function should return exactly `True` but returns `"yes"`, only `is True` catches it. And `is None` is the standard Python way to check for `None`.

## Reading pytest's diffs

When strings, lists or dictionaries don't match, pytest shows **what** differs, not just that they differ. A function that summarises an order:

```python
def summarise(order):
    total = sum(item["price"] * item["qty"] for item in order)
    return {"items": len(order), "total": total, "status": "ok"}
```

```python
def test_summarise():
    order = [{"price": 250, "qty": 2}, {"price": 100, "qty": 1}]
    assert summarise(order) == {"items": 2, "total": 500, "status": "ok"}
```

```text
E       AssertionError: assert {'items': 2, ...status': 'ok'} == {'items': 2, ...status': 'ok'}
E         
E         Omitting 2 identical items, use -vv to show
E         Differing items:
E         {'total': 600} != {'total': 500}
E         Use -v to get more diff
```

pytest hides the two matching keys and shows the one that differs: `total` is 600, but the test expected 500. Who's right? 250 × 2 + 100 × 1 = 600. The **test** has an arithmetic mistake. (Tests are code too, and can be wrong; lesson 1.3.) Run `pytest -v` or `-vv` to see the full values.

For strings, pytest marks the differing characters:

```text
E       AssertionError: assert 'Hello, Dina' == 'Hello, Dina!'
E         
E         - Hello, Dina!
E         ?            -
E         + Hello, Dina
```

The `-` line is the expected value, the `+` line is the actual value, and the `?` line points at the difference: the missing `!`.

## Common mistakes

- **Forgetting to call the function.** `assert celsius_to_fahrenheit == 32` compares the function object itself with 32. It always fails, and the message is confusing. You need `celsius_to_fahrenheit(0)`.
- **Comparing floats with `==`.** Use `pytest.approx`.
- **`assert result` when you mean a specific value.** It passes for any truthy value. Compare with the exact expected value.
- **Calculating the expected value with the same code you're testing.** `assert area(3) == area(3)` always passes. Work expected values out independently, by hand or from a reliable source.

## Try it

Write tests for this function. Include an exact `int` case, a float case and an empty list.

```python
def average(numbers):
    if not numbers:
        return None
    return sum(numbers) / len(numbers)
```

Possible answer:

```python
import pytest

from stats import average


def test_average_of_whole_numbers():
    assert average([2, 4, 6]) == 4


def test_average_with_fraction():
    assert average([0.1, 0.2]) == pytest.approx(0.15)


def test_average_of_empty_list_is_none():
    assert average([]) is None
```

(`average([2, 4, 6])` returns the float `4.0`, and `4.0 == 4` is `True` in Python, so exact comparison is fine for whole results.)

## Summary

- Structure tests as arrange, act, assert.
- Use `==` for ints, text, lists and dictionaries; `pytest.approx` for calculated floats; `is True`, `is False` and `is None` for exact identity.
- pytest's diffs show exactly which characters, items or keys differ; use `-v` or `-vv` for more detail.
- Work out expected values independently; a test can be wrong too.

## Key terms

- **Arrange, act, assert:** The three steps of a typical test: prepare, call, check.
- **Floating-point number (float):** A number with a fractional part, stored in binary and subject to tiny rounding errors.
- **pytest.approx:** A pytest helper that compares numbers with a small tolerance.
- **Truthy:** A value that counts as true in a condition, such as a non-empty string or a non-zero number.
- **Diff:** A display of the differences between an expected and an actual value.
