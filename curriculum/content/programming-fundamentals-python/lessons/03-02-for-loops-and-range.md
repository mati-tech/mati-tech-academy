---
title: for loops and range
module: 3
position: 2
minutes: 25
objectives:
  - Loop over the characters of a string and the items of a list with for
  - Generate sequences of numbers with range()
  - Skip items with continue and stop early with break
skills: [python-control-flow]
sources:
  - title: "The Python Tutorial: for statements and the range() function"
    url: https://docs.python.org/3/tutorial/controlflow.html#for-statements
  - title: "Python docs: range"
    url: https://docs.python.org/3/library/stdtypes.html#range
---

## Why this matters

Often you know exactly what to repeat over: every student in a class, every line in a file, every number from 1 to 100. A `for` loop goes through a collection **one item at a time** and stops by itself at the end. It's the loop you'll write most often.

## for over a collection

```python
for letter in "Python":
    print(letter)
```

This prints P, y, t, h, o, n, each on its own line. The variable `letter` takes each value in turn; you can give it any name.

The same works for a **list**, a collection of values in square brackets (you'll study lists properly in module 5):

```python
friends = ["Anna", "Ivan", "Olga"]
for name in friends:
    print(f"Hello, {name}!")
print("Done")
```

```text
Hello, Anna!
Hello, Ivan!
Hello, Olga!
Done
```

## range(): loops over numbers

`range()` produces a sequence of whole numbers:

| Call | Numbers |
| --- | --- |
| `range(5)` | 0, 1, 2, 3, 4 |
| `range(1, 6)` | 1, 2, 3, 4, 5 |
| `range(0, 11, 2)` | 0, 2, 4, 6, 8, 10 |
| `range(5, 0, -1)` | 5, 4, 3, 2, 1 |

The rule: `range(start, stop, step)` starts at `start`, goes up by `step`, and **stops before** `stop`. That "stop before" catches everyone at first: `range(1, 10)` ends at 9.

```python
for i in range(1, 4):
    print(f"Round {i}")
```

```text
Round 1
Round 2
Round 3
```

### A multiplication table

```python
n = 7
for i in range(1, 11):
    print(f"{n} x {i} = {n * i}")
```

This prints the 7 times table from `7 x 1 = 7` to `7 x 10 = 70`.

## continue and break

`continue` skips the rest of this iteration and moves on to the next item. `break` leaves the loop completely (it works the same as in a `while` loop).

```python
for number in range(1, 11):
    if number % 3 == 0:
        continue          # skip multiples of 3
    if number > 8:
        break             # stop after 8
    print(number)
```

This prints 1, 2, 4, 5, 7 and 8.

## for or while?

| Use `for` when… | Use `while` when… |
| --- | --- |
| you go through every item of a collection | you repeat until something happens |
| you know how many times (use `range`) | you don't know how many times in advance |
| Example: print every name in a list | Example: ask until the answer is valid |

## Example: adding up numbers

```python
total = 0
for number in range(1, 101):
    total += number
print(f"1 + 2 + ... + 100 = {total}")
```

This prints `1 + 2 + ... + 100 = 5050`.

## Try it

1. Print the even numbers from 2 to 20 using `range` with a step.
2. Print a countdown from 10 to 1 with `range`, then `Happy New Year!`.
3. Ask the user for a word and print each letter with its position: `1: P`, `2: y`, … (Hint: keep a counter, or look up `enumerate()`.)

## Summary

- `for item in collection:` runs the block once for every item.
- `range(start, stop, step)` gives numbers from start up to, but not including, stop.
- `continue` skips to the next item; `break` leaves the loop.
- Use `for` for known collections and counts, `while` for "until something happens".

## Key terms

- **for loop:** A loop that goes through the items of a collection one by one.
- **range():** A function that produces a sequence of whole numbers.
- **Loop variable:** The variable that takes each item's value in a for loop.
- **continue:** A statement that skips to the next iteration.
- **List:** A collection of values in square brackets, like `["a", "b"]`.
