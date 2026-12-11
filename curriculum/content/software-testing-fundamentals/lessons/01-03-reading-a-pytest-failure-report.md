---
title: Reading a pytest failure report
module: 1
position: 3
minutes: 20
objectives:
  - Find the failing test, the failing line and the values involved
  - Follow a traceback from the test into the code
  - Tell an assertion failure from an error raised by the code
  - Decide whether the code or the test is wrong
skills: [pytest-automation, debugging]
sources:
  - title: "pytest: How to write and report assertions in tests"
    url: https://docs.pytest.org/en/stable/how-to/assert.html
  - title: "pytest: Get started"
    url: https://docs.pytest.org/en/stable/getting-started.html
---

## Why this matters

When a test fails, pytest gives you a report. If you can't read it, you guess, change random things and waste an afternoon. If you can, you usually know within a minute which line failed, with which values, and what kind of problem you have. A failure isn't a disaster; it's information.

## A deliberate failure

Create `test_failures.py`:

```python
def divide(a, b):
    return a / b


def test_divide_normal():
    assert divide(10, 2) == 5


def test_divide_by_zero():
    assert divide(10, 0) == 0
```

```text
$ pytest
============================= test session starts ==============================
platform linux -- Python 3.13.18, pytest-9.1.1, pluggy-1.6.0
rootdir: /home/student/testing-course/failures
collected 2 items

test_failures.py .F                                                      [100%]

=================================== FAILURES ===================================
_____________________________ test_divide_by_zero ______________________________

    def test_divide_by_zero():
>       assert divide(10, 0) == 0
               ^^^^^^^^^^^^^

test_failures.py:10: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

a = 10, b = 0

    def divide(a, b):
>       return a / b
               ^^^^^
E       ZeroDivisionError: division by zero

test_failures.py:2: ZeroDivisionError
=========================== short test summary info ============================
FAILED test_failures.py::test_divide_by_zero - ZeroDivisionError: division by...
========================= 1 failed, 1 passed in 0.02s ==========================
```

(The `^^^^^` markers come from Python 3.11 and newer, which underline the exact expression. Older Pythons don't show them.)

## Read it in four steps

**1. Which test failed?** The progress line `test_failures.py .F` says the first test passed and the second failed. The heading `test_divide_by_zero` in the FAILURES section names it.

**2. Which line in the test?** The `>` marks the line that was running: `assert divide(10, 0) == 0`. Below it, `test_failures.py:10` gives the file and line number, so you can jump straight there in your editor.

**3. Follow the traceback.** The dashed line `_ _ _ _` means "this line called into another function". pytest then shows the code of `divide`, with its argument values (`a = 10, b = 0`), and marks `return a / b` as the line where things went wrong. The `E` line gives the exception: `ZeroDivisionError: division by zero`. This chain of calls is the **traceback**.

**4. Read the short summary.** The last section lists each failure in one line: `FAILED file::test_name - reason`. When many tests fail, start here for an overview. (Long reasons are cut off with `...`.)

## Assertion failures and errors

That report shows the code **crashing**: `divide` raised an exception, and the `assert` never got a value to compare. Compare it with a test where the code runs fine but returns the wrong value:

```python
def test_divide_ten_by_four():
    assert divide(10, 4) == 2
```

```text
=================================== FAILURES ===================================
___________________________ test_divide_ten_by_four ____________________________

    def test_divide_ten_by_four():
>       assert divide(10, 4) == 2
E       assert 2.5 == 2
E        +  where 2.5 = divide(10, 4)

test_failures.py:10: AssertionError
```

There's no traceback into `divide`, because `divide` didn't crash. It returned 2.5, and the comparison with 2 was false. The line ends with `AssertionError`.

| | Assertion failure | Error (exception) |
| --- | --- | --- |
| What happened | The code ran and returned a value that didn't match | The code raised an exception before a value was compared |
| Last part of the report | `AssertionError`, with `assert X == Y` and `+ where` lines | The exception's name, such as `ZeroDivisionError`, and a traceback into your code |
| Typical cause | Wrong logic or a wrong expectation | A crash: bad input, missing file, a `None` where a value was expected |

## The code or the test?

A failure tells you that the code and the test **disagree**. It doesn't tell you which one is right. You need the requirement:

- If dividing 10 by 4 should give 2.5, the **test** is wrong: fix the expected value.
- If the requirement says "dividing by zero returns 0", the **code** is wrong: `divide` needs a check.
- If the requirement says "dividing by zero is an error", the test should check that the error is raised. You'll learn how in lesson 2.2.

Never "fix" a failing test by simply copying the actual value into it without checking the requirement. That turns a useful alarm into a test that confirms the bug.

## Common mistakes

- **Changing code before reading the report.** Read it fully: which test, which line, which values, assertion or error?
- **Ignoring the `+ where` lines.** They tell you where each value came from, such as `2.5 = divide(10, 4)`.
- **Assuming the code is always wrong** (or always right). Check the requirement.
- **Reading only the first failure.** When several tests fail, the pattern (which ones fail, which pass) often points to the cause.

## Try it

A test reports:

```text
>       assert total_price([300, 200], discount=0.1) == 450
E       assert 500 == 450
E        +  where 500 = total_price([300, 200], discount=0.1)
```

1. Is this an assertion failure or an error?
2. What did the function return, and what did the test expect?
3. What's your first guess about the bug?

Possible answers:

1. An assertion failure: the function returned a value and the comparison failed.
2. It returned 500; the test expected 450.
3. 500 is the total without the discount, so the function probably ignores the `discount` argument. Check the code, and the requirement, before changing anything.

## Summary

- Find the failing test in the progress line and the FAILURES heading; the `>` marks the line and `file:line` tells you where it is.
- A traceback follows the calls from the test into your code, with argument values and the line that raised.
- An assertion failure means wrong value; an error means the code raised an exception.
- A failure means code and test disagree; use the requirement to decide which to fix.

## Key terms

- **Traceback:** The list of function calls that led to an exception.
- **Assertion failure:** A test failing because an `assert` comparison was false.
- **Exception:** An error raised while code runs, such as `ZeroDivisionError`.
- **Short test summary:** The one-line-per-failure list at the end of a pytest report.
