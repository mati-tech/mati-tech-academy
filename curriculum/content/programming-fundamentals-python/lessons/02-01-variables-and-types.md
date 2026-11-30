---
title: Variables and types
module: 2
position: 1
minutes: 25
objectives:
  - Store values in variables with clear names
  - Use strings, integers, floats and booleans
  - Calculate with arithmetic operators and build text with f-strings
skills: [python-variables-types]
sources:
  - title: "The Python Tutorial: An Informal Introduction to Python"
    url: https://docs.python.org/3/tutorial/introduction.html
  - title: "PEP 8: Style Guide for Python Code (naming conventions)"
    url: https://peps.python.org/pep-0008/
  - title: "The Python Tutorial: Floating-Point Arithmetic"
    url: https://docs.python.org/3/tutorial/floatingpoint.html
---

## Why this matters

Programs work with data: prices, names, scores, temperatures. **Variables** let a program remember that data and use it later, and **types** decide what you can do with it. You can add two numbers, but what does it mean to "add" two names? Python has an answer for that too.

## Variables

A **variable** is a name that refers to a value. You create one with `=`:

```python
city = "Moscow"
students = 25
print(city, students)
```

Read `=` as "**is set to**", not "equals". You can change a variable later, and use its old value to calculate the new one:

```python
score = 10
score = score + 5
print(score)  # 15
```

### Naming rules

- Names can contain letters, digits and `_`, but can't start with a digit: `total2` is fine, `2total` is not.
- Names are case-sensitive: `age` and `Age` are different variables.
- Python's style guide (PEP 8) uses **snake_case**: lowercase words joined by underscores, like `total_price`.
- Choose names that say what the value means: `price_per_kg` beats `x`.

## The four basic types

| Type | Name in Python | Examples |
| --- | --- | --- |
| Whole number | `int` | `25`, `-3`, `0` |
| Decimal number | `float` | `3.14`, `-0.5`, `2.0` |
| Text | `str` (string) | `"Anna"`, `'42'`, `""` |
| True or false | `bool` (boolean) | `True`, `False` |

`type()` tells you the type of any value:

```python
>>> type(25)
<class 'int'>
>>> type(2.5)
<class 'float'>
>>> type("25")
<class 'str'>
>>> type(True)
<class 'bool'>
```

Note that `"25"` in quotes is a **string**, not a number.

## Arithmetic

```python
>>> 7 + 2
9
>>> 7 - 2
5
>>> 7 * 2
14
>>> 7 / 2
3.5
>>> 7 // 2
3
>>> 7 % 2
1
>>> 2 ** 10
1024
```

| Operator | Meaning |
| --- | --- |
| `/` | Division; the result is always a float |
| `//` | Whole-number division (rounds down) |
| `%` | Remainder: `7 % 2` is `1`, handy for "is it even?" |
| `**` | Power: `2 ** 10` is 2 to the 10th |

Python follows the usual maths order: brackets first, then `**`, then `* / // %`, then `+ -`. When in doubt, add brackets.

> [!NOTE]
> Floats are stored in binary, so some decimals can't be represented exactly: `0.1 + 0.2` gives `0.30000000000000004`. This is normal in every programming language. Use `round(value, 2)` when you display money or measurements.

## Working with strings

```python
>>> first = "Anna"
>>> last = "Petrova"
>>> first + " " + last
'Anna Petrova'
>>> "ha" * 3
'hahaha'
>>> len(first)
4
>>> first.upper()
'ANNA'
```

`+` joins strings, `*` repeats them, and `len()` counts characters. Methods like `.upper()`, `.lower()` and `.strip()` (removes spaces at both ends) give you a changed copy of the string.

### f-strings: putting values into text

The easiest way to build text from variables is an **f-string**: put `f` before the quotes and variables inside `{}`:

```python
name = "Anna"
hours = 6.5
print(f"{name} studied {hours} hours this week.")
print(f"That's {hours * 60} minutes.")
print(f"Price: {19.987:.2f} rubles")
```

Output:

```text
Anna studied 6.5 hours this week.
That's 390.0 minutes.
Price: 19.99 rubles
```

`:.2f` after a value means "show it with 2 decimal places".

> [!WARNING]
> `"Age: " + 25` is a `TypeError`: you can't add a string and a number. Use an f-string, `f"Age: {25}"`, or convert the number with `str(25)`.

## Booleans

A **boolean** is either `True` or `False` (capital T and F). Comparisons produce booleans:

```python
>>> 5 > 3
True
>>> 10 == 9
False
```

Note the double `==` for "is equal to"; a single `=` assigns a variable. You'll use booleans for decisions in lesson 3 of this module.

## Example: a shopping receipt

```python
item = "Notebook"
price = 149.90
quantity = 3
total = price * quantity
print(f"{quantity} x {item} at {price:.2f} = {total:.2f} rubles")
```

Output: `3 x Notebook at 149.90 = 449.70 rubles`

## Try it

Create variables for your name, your age and your height in metres. Print one sentence with an f-string that uses all three, and a second line saying how many months old you are (age × 12).

## Summary

- A variable is a name for a value; `=` sets it.
- Use clear snake_case names.
- `int`, `float`, `str` and `bool` are the basic types; `type()` shows which one you have.
- `/` always gives a float; `//` and `%` give the whole part and the remainder.
- Build text with f-strings: `f"Hello {name}"`.

## Key terms

- **Variable:** A name that refers to a value.
- **int:** A whole number.
- **float:** A number with a decimal point.
- **str:** A string of text.
- **bool:** A value that is either True or False.
- **f-string:** A string starting with f that fills in values written inside curly brackets.
