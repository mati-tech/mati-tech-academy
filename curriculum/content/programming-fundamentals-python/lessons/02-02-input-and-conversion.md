---
title: Input and conversion
module: 2
position: 2
minutes: 20
objectives:
  - Read text from the user with input()
  - Convert between strings and numbers with int(), float() and str()
  - Check input before converting it, so the program doesn't crash
skills: [python-variables-types]
sources:
  - title: "Python docs: Built-in functions (input, int, float, str, round)"
    url: https://docs.python.org/3/library/functions.html
  - title: "Python docs: String methods (isdigit, strip)"
    url: https://docs.python.org/3/library/stdtypes.html#string-methods
---

## Why this matters

So far your programs always do the same thing. Real programs react to the person using them: they ask for a name, a price, a choice. To do that, you read **input**, and because input always arrives as text, you need to **convert** it before you can calculate with it.

## input()

`input()` shows a message, waits for the user to type something and press Enter, and gives back what they typed:

```python
name = input("What's your name? ")
print(f"Nice to meet you, {name}!")
```

Running it:

```text
What's your name? Anna
Nice to meet you, Anna!
```

End the message with a space so the user's answer doesn't stick to it.

## input() always gives a string

Even if the user types a number, `input()` returns a **string**:

```python
age = input("How old are you? ")
print(type(age))
```

This prints `<class 'str'>`. So this doesn't do what you'd expect:

```python
age = input("How old are you? ")
print(age + 1)
```

It fails with `TypeError: can only concatenate str (not "int") to str`, because `"21" + 1` mixes text and a number.

## Converting types

| Function | Converts to | Example |
| --- | --- | --- |
| `int(x)` | Whole number | `int("21")` → `21` |
| `float(x)` | Decimal number | `float("2.5")` → `2.5` |
| `str(x)` | String | `str(21)` → `"21"` |
| `round(x, n)` | Rounded number | `round(2.567, 2)` → `2.57` |

Convert the input as soon as you read it:

```python
age = int(input("How old are you? "))
print(f"Next year you will be {age + 1}.")
```

```python
>>> int("42")
42
>>> float("3.75")
3.75
>>> int(3.99)
3
>>> str(10) + " items"
'10 items'
```

Note that `int(3.99)` cuts off the decimals; it doesn't round. Use `round()` to round.

## When conversion fails

If the text isn't a valid number, conversion raises a `ValueError`:

```python
>>> int("twenty")
Traceback (most recent call last):
  ...
ValueError: invalid literal for int() with base 10: 'twenty'
```

In module 6 you'll learn to catch errors with `try` and `except`. For now, you can **check** the text first. The string method `.isdigit()` is `True` when every character is a digit:

```python
answer = input("How many tickets? ").strip()
if answer.isdigit():
    tickets = int(answer)
    print(f"Total: {tickets * 350} rubles")
else:
    print("Please type a whole number, like 2.")
```

`.strip()` removes spaces the user typed by accident at the start or end. (The `if` statement is explained in the next lesson; here it simply chooses between the two messages.)

> [!NOTE]
> `.isdigit()` is `False` for negative numbers and decimals like `-3` or `2.5`. It's a simple check for whole, positive numbers. Module 6 shows a check that works for any number.

## Example: a tip calculator

```python
bill = float(input("Bill amount: "))
tip_percent = int(input("Tip in percent: "))
tip = bill * tip_percent / 100
total = bill + tip
print(f"Tip: {tip:.2f}")
print(f"Total to pay: {total:.2f}")
```

```text
Bill amount: 2400
Tip in percent: 10
Tip: 240.00
Total to pay: 2640.00
```

## Try it

Write `rectangle.py`: ask for the width and height of a room in metres (decimals allowed), then print the area in square metres with 2 decimal places.

Expected for 3.5 and 4.2: `Area: 14.70 m²`.

## Summary

- `input("message ")` waits for the user and returns what they typed, always as a string.
- Convert with `int()`, `float()` and `str()`; round with `round()`.
- Converting invalid text raises `ValueError`.
- `.strip()` removes extra spaces; `.isdigit()` checks for a whole positive number.

## Key terms

- **Input:** Data a program receives, for example from the keyboard.
- **Type conversion:** Turning a value of one type into another, such as `int("5")`.
- **ValueError:** The error raised when a value has the right type but an invalid content, like `int("abc")`.
- **Method:** A function that belongs to a value, called with a dot: `name.strip()`.
