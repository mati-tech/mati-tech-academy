---
title: Fix the shopping program
kind: exercise
submit: [text, file]
points: 15
minutes: 45
---

## Task

This program should read prices until the user types `done`, then print the number of items, the total, the most expensive item and the average price. It contains **four bugs**. Some crash it, some give wrong answers.

```python
def summarise(prices):
    total = 0
    for i in range(1, len(prices)):
        total += prices[i]
    most = 0
    for p in prices:
        if p > most:
            most = p
            return total, most

prices = []
entry = input("Price (or done): ")
while entry != "done":
    prices.append(entry)
    entry = input("Price (or done): ")

total, most = summarise(prices)
print(f"Items: {len(prices)}")
print(f"Total: {total}")
print(f"Most expensive: {total}")
print(f"Average: {total / len(prices):.2f}")
```

With the input `120`, `80`, `300`, `done`, the correct output is:

```text
Items: 3
Total: 500.0
Most expensive: 300.0
Average: 166.67
```

1. Find and fix all four bugs. Use print debugging **and** the VS Code debugger at least once each.
2. Make the program handle the user typing `done` straight away (no prices) with a friendly message instead of a crash. That's a fifth problem to fix.
3. Make it ask again if the user types something that isn't a number.

## What to hand in

Your fixed program, and for each bug: what the symptom was, how you found it, and how you fixed it.

## How it's graded

| Criterion | Points |
| --- | --- |
| All four bugs found and fixed | 8 |
| Each bug explained: symptom, how found, fix | 3 |
| Empty input handled without a crash | 2 |
| Non-numeric input asked again | 2 |
