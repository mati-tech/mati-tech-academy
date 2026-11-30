---
title: Loop patterns
module: 3
position: 3
minutes: 30
objectives:
  - Count items that match a condition
  - Add up values and calculate an average
  - Search for an item and stop when it's found
  - Find the largest and smallest value
skills: [python-control-flow]
sources:
  - title: "The Python Tutorial: More Control Flow Tools"
    url: https://docs.python.org/3/tutorial/controlflow.html
  - title: "Python docs: Built-in functions (len, sum, max, min)"
    url: https://docs.python.org/3/library/functions.html
---

## Why this matters

Most loops you'll ever write follow a handful of patterns: counting, adding up, searching, and finding the biggest or smallest. Once you recognise them, a new problem stops being "how do I even start?" and becomes "ah, this is a counting loop".

All examples in this lesson use the same data: a week of midday temperatures.

```python
temps = [12, 17, 21, 19, 24, 15, 22]
```

## Pattern 1: counting

**Question:** On how many days was it warmer than 20°C?

Start a counter at 0, and add 1 each time an item matches:

```python
temps = [12, 17, 21, 19, 24, 15, 22]

warm_days = 0
for t in temps:
    if t > 20:
        warm_days += 1
print(f"Warm days: {warm_days}")
```

Output: `Warm days: 3`

## Pattern 2: adding up (accumulating)

**Question:** What was the average temperature?

Start a total at 0 and add every item. The average is the total divided by the number of items:

```python
temps = [12, 17, 21, 19, 24, 15, 22]

total = 0
for t in temps:
    total += t
average = total / len(temps)
print(f"Total: {total}, average: {average:.1f}")
```

Output: `Total: 130, average: 18.6`

The variable that collects the result (`total`) is called an **accumulator**. The same idea builds up a string or a list.

## Pattern 3: searching

**Question:** Was there a day of exactly 19°C, and which day was it?

Go through the items; when you find a match, remember it and **stop** with `break`:

```python
temps = [12, 17, 21, 19, 24, 15, 22]

found_day = None
day = 1
for t in temps:
    if t == 19:
        found_day = day
        break
    day += 1

if found_day is None:
    print("No day with 19°C.")
else:
    print(f"19°C on day {found_day}.")
```

Output: `19°C on day 4.`

`None` is Python's special "no value" value. Starting with `None` and checking `is None` afterwards tells you whether the search found anything.

If you only need yes or no, Python has a shortcut: the `in` operator.

```python
>>> temps = [12, 17, 21, 19, 24, 15, 22]
>>> 19 in temps
True
>>> 30 in temps
False
```

## Pattern 4: largest and smallest

**Question:** What was the warmest temperature?

Assume the first item is the largest so far, then compare every item with it:

```python
temps = [12, 17, 21, 19, 24, 15, 22]

warmest = temps[0]
for t in temps:
    if t > warmest:
        warmest = t
print(f"Warmest: {warmest}")
```

Output: `Warmest: 24`

`temps[0]` means "the first item" (counting starts at 0; more in module 5). Starting with the first item, rather than with 0, makes the code work even when every value is negative.

## Built-in shortcuts

Python has built-in functions for the simplest cases:

```python
>>> temps = [12, 17, 21, 19, 24, 15, 22]
>>> len(temps)
7
>>> sum(temps)
130
>>> max(temps)
24
>>> min(temps)
12
```

Use them whenever they fit. Still learn the patterns: real problems usually add a twist the built-ins don't cover, like "the warmest **weekend** day" or "how many days in a row it rained".

> [!TIP]
> When you face a new problem, ask: am I **counting** something, **adding** something, **searching** for something, or looking for the **biggest or smallest**? Then start from that pattern.

## Example: combining patterns

Read exam scores until the user types `done`, then report how many passed (50 or more), the average and the best score:

```python
passed = 0
total = 0
count = 0
best = None

entry = input("Score (or 'done'): ")
while entry != "done":
    score = int(entry)
    count += 1
    total += score
    if score >= 50:
        passed += 1
    if best is None or score > best:
        best = score
    entry = input("Score (or 'done'): ")

if count > 0:
    print(f"{passed} of {count} passed, average {total / count:.1f}, best {best}")
else:
    print("No scores entered.")
```

```text
Score (or 'done'): 67
Score (or 'done'): 45
Score (or 'done'): 88
Score (or 'done'): done
2 of 3 passed, average 66.7, best 88
```

## Try it

Using `temps = [12, 17, 21, 19, 24, 15, 22]`:

1. Count the days colder than 18°C.
2. Find the coldest temperature without using `min()`.
3. Find the **first** day (1 to 7) that was warmer than 20°C.

Answers: 3; 12; day 3.

## Summary

- **Counting:** start at 0, add 1 for each match.
- **Accumulating:** start at 0 (or an empty value) and add every item.
- **Searching:** loop, remember the match, `break`; use `None` for "not found"; `in` for yes/no.
- **Largest/smallest:** start with the first item and compare.
- `len()`, `sum()`, `max()` and `min()` handle the simple cases.

## Key terms

- **Counter:** A variable that counts how many times something happened.
- **Accumulator:** A variable that collects a running total or result.
- **None:** Python's value for "nothing" or "not found yet".
- **in:** An operator that checks whether a value is in a collection.
