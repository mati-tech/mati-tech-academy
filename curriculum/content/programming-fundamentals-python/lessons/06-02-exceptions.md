---
title: Exceptions
module: 6
position: 2
minutes: 25
objectives:
  - Handle errors with try and except instead of crashing
  - Catch specific exception types and use else and finally
  - Raise your own exceptions for invalid values
skills: [python-files-exceptions]
sources:
  - title: "The Python Tutorial: Errors and Exceptions"
    url: https://docs.python.org/3/tutorial/errors.html
  - title: "Python docs: Built-in exceptions"
    url: https://docs.python.org/3/library/exceptions.html
---

## Why this matters

Users type letters where you expect numbers, files go missing, and network connections drop. A program that crashes with a traceback every time is frustrating to use. **Exception handling** lets your program notice the problem, explain it in plain words and carry on, or fail cleanly.

## try and except

Put the code that might fail in a `try` block, and what to do if it fails in an `except` block:

```python
text = input("Enter a number: ")
try:
    number = int(text)
    print(f"Double: {number * 2}")
except ValueError:
    print(f"'{text}' is not a whole number.")
print("Program continues.")
```

```text
Enter a number: ten
'ten' is not a whole number.
Program continues.
```

If no error happens, the `except` block is skipped. If `int(text)` raises a `ValueError`, Python jumps straight to the matching `except` block, and the rest of the `try` block is skipped.

## Asking until the input is valid

Combine `try` with a loop to keep asking until the user gives a valid answer. This version works for any number, including negatives and decimals, unlike `.isdigit()`:

```python
while True:
    try:
        price = float(input("Price: "))
        break
    except ValueError:
        print("Please type a number, like 199.90.")

print(f"With VAT: {price * 1.2:.2f}")
```

```text
Price: abc
Please type a number, like 199.90.
Price: 99.5
With VAT: 119.40
```

## Catching specific exceptions

Catch the exception types you **expect**, each with its own message:

```python
def safe_divide(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        print("You can't divide by zero.")
    except TypeError:
        print("Both values must be numbers.")

print(safe_divide(10, 2))
print(safe_divide(10, 0))
print(safe_divide(10, "2"))
```

```text
5.0
You can't divide by zero.
None
Both values must be numbers.
None
```

When an exception is handled, the function ends without a `return` value, so it gives back `None`.

Common exception types:

| Exception | Typical cause |
| --- | --- |
| `ValueError` | Right type, wrong content: `int("abc")` |
| `TypeError` | Wrong type: `"5" + 3` |
| `ZeroDivisionError` | Dividing by zero |
| `FileNotFoundError` | Opening a file that doesn't exist for reading |
| `KeyError` | A missing dictionary key |
| `IndexError` | A list index that's out of range |

To see the error's own message, name it with `as`:

```python
try:
    with open("missing.txt", encoding="utf-8") as f:
        data = f.read()
except FileNotFoundError as error:
    print(f"Couldn't open the file: {error}")
```

This prints `Couldn't open the file: [Errno 2] No such file or directory: 'missing.txt'`.

> [!WARNING]
> Avoid a bare `except:` or `except Exception:` that silently does nothing. It hides every error, including your own typos, and makes bugs very hard to find. Catch the specific exceptions you expect and can do something about.

## else and finally

- `else` runs only if the `try` block finished **without** an exception. Put code there that should run only on success.
- `finally` runs **always**, error or not. It's used for clean-up.

```python
def read_age(text):
    try:
        age = int(text)
    except ValueError:
        print("Not a number.")
    else:
        print(f"Age accepted: {age}")
    finally:
        print("Check finished.")

read_age("25")
read_age("old")
```

```text
Age accepted: 25
Check finished.
Not a number.
Check finished.
```

## Raising your own exceptions

Your functions can raise exceptions too, when they receive a value that makes no sense. That's better than quietly returning a wrong answer:

```python
def set_discount(percent):
    if not 0 <= percent <= 100:
        raise ValueError(f"discount must be 0–100, got {percent}")
    return percent

try:
    set_discount(150)
except ValueError as error:
    print(f"Error: {error}")
```

Output: `Error: discount must be 0–100, got 150`

The caller decides what to do: show a message, ask again, or let the program stop.

## Example: loading data that might be broken

```python
import csv

with open("sales.csv", "w", newline="", encoding="utf-8") as f:
    f.write("item,amount\ncoffee,180\ntea,abc\ncake,250\n")

total = 0
skipped = 0
try:
    with open("sales.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                total += float(row["amount"])
            except ValueError:
                print(f"Skipping bad amount for {row['item']}: {row['amount']!r}")
                skipped += 1
except FileNotFoundError:
    print("sales.csv not found.")
else:
    print(f"Total: {total:.2f} ({skipped} rows skipped)")
```

```text
Skipping bad amount for tea: 'abc'
Total: 430.00 (1 rows skipped)
```

One bad row doesn't stop the whole report, and a missing file gives a clear message instead of a traceback. (`!r` in an f-string shows the value with quotes, which makes empty or odd values visible.)

## Try it

1. Write `ask_int(prompt)` that keeps asking until the user types a whole number, then returns it.
2. Write a program that asks for a file name and prints how many lines it has, or a friendly message if the file doesn't exist.
3. Write `withdraw(balance, amount)` that raises a `ValueError` if `amount` is negative or larger than `balance`, and otherwise returns the new balance. Call it inside `try`.

## Summary

- `try` holds code that may fail; `except SomeError` handles that error.
- Wrap input conversion in a loop with `try` to ask until the answer is valid.
- Catch specific exceptions; never silently swallow all errors.
- `else` runs on success, `finally` runs always.
- `raise ValueError("message")` signals that a function got an invalid value.

## Key terms

- **Exception handling:** Responding to errors with try and except instead of crashing.
- **try block:** Code that might raise an exception.
- **except block:** Code that runs when a specific exception happens.
- **finally:** A block that runs whether or not an exception happened.
- **raise:** A statement that signals an exception.
