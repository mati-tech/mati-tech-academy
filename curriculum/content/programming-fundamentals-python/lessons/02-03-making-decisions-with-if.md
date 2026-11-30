---
title: Making decisions with if
module: 2
position: 3
minutes: 25
objectives:
  - Compare values with comparison operators
  - Choose between actions with if, elif and else
  - Combine conditions with and, or and not
  - Indent code blocks correctly
skills: [python-control-flow]
sources:
  - title: "The Python Tutorial: More Control Flow Tools (if statements)"
    url: https://docs.python.org/3/tutorial/controlflow.html
  - title: "Python docs: Boolean operations (and, or, not)"
    url: https://docs.python.org/3/reference/expressions.html#boolean-operations
---

## Why this matters

Useful programs make decisions: let the user in if the password is right, charge less for students, warn when the battery is low. In Python, decisions are made with `if`. Combined with the input you learned in the last lesson, this lets your programs respond differently to different people.

## Comparisons

A comparison asks a yes-or-no question and gives back `True` or `False`:

| Operator | Means | Example | Result |
| --- | --- | --- | --- |
| `==` | equal to | `5 == 5` | `True` |
| `!=` | not equal to | `5 != 3` | `True` |
| `<` | less than | `3 < 5` | `True` |
| `>` | greater than | `3 > 5` | `False` |
| `<=` | less than or equal | `5 <= 5` | `True` |
| `>=` | greater than or equal | `4 >= 5` | `False` |

Strings can be compared too: `"yes" == "yes"` is `True`, but `"Yes" == "yes"` is `False`, because case matters.

## if, elif and else

```python
temperature = 28

if temperature > 25:
    print("It's hot. Take water.")
    print("Wear a hat.")
print("Have a nice day!")
```

- The line with `if` ends with a **colon** `:`.
- The lines that belong to the `if` are **indented** by 4 spaces. They run only when the condition is `True`.
- The first line that isn't indented is outside the `if` and always runs.

Add `else` for what to do otherwise, and `elif` ("else if") for more choices:

```python
score = 74

if score >= 90:
    grade = "A"
elif score >= 75:
    grade = "B"
elif score >= 60:
    grade = "C"
else:
    grade = "F"

print(f"Score {score}: grade {grade}")
```

This prints `Score 74: grade C`. Python checks the conditions **from top to bottom** and runs only the **first** block whose condition is true; the rest are skipped. That's why the order matters: if `score >= 60` came first, a score of 95 would get a C.

> [!WARNING]
> Indentation is part of Python's grammar. Mixing different numbers of spaces gives an `IndentationError`, and indenting the wrong line changes what the program does. Use 4 spaces (VS Code inserts them when you press Tab).

## and, or, not

Combine conditions:

| Operator | True when… | Example |
| --- | --- | --- |
| `and` | **both** sides are true | `age >= 18 and has_ticket` |
| `or` | **at least one** side is true | `day == "Sat" or day == "Sun"` |
| `not` | the condition is false | `not is_member` |

```python
age = 20
is_student = True

if age < 7 or age >= 65:
    price = 0
elif is_student and age < 26:
    price = 150
else:
    price = 300

print(f"Ticket price: {price} rubles")
```

This prints `Ticket price: 150 rubles`.

Python also lets you chain comparisons the way you'd write them in maths: `0 <= score <= 100` means "score is between 0 and 100".

> [!TIP]
> A common mistake: `if day == "Sat" or "Sun":` is always true, because `"Sun"` on its own counts as true. Write the full comparison on both sides: `day == "Sat" or day == "Sun"`.

## Example: is the number even?

```python
number = int(input("Enter a whole number: "))

if number % 2 == 0:
    print(f"{number} is even.")
else:
    print(f"{number} is odd.")
```

`number % 2` is the remainder after dividing by 2: 0 for even numbers, 1 for odd ones.

## Try it

Write `password.py`: ask for a password; if it's exactly `python123`, print `Access granted`, otherwise print `Access denied`. Then extend it: if the password is shorter than 8 characters, print `Too short` before checking it. (Hint: `len(password) < 8`.)

## Summary

- Comparisons (`==`, `!=`, `<`, `>`, `<=`, `>=`) give `True` or `False`.
- `if` runs a block when its condition is true; `elif` adds more choices; `else` catches everything else.
- Only the first true branch runs, so order your conditions carefully.
- Blocks are marked by a colon and 4-space indentation.
- Combine conditions with `and`, `or` and `not`.

## Key terms

- **Condition:** An expression that is either True or False.
- **Comparison operator:** A symbol that compares two values, like `==` or `<`.
- **Branch:** One of the possible paths in an if/elif/else statement.
- **Indentation:** Spaces at the start of a line that show which block it belongs to.
- **Boolean operator:** `and`, `or` or `not`, used to combine conditions.
