---
title: Step counter report
kind: homework
submit: [text, file]
points: 15
minutes: 40
---

## Task

A fitness tracker recorded these daily step counts for two weeks:

```python
steps = [8200, 10450, 6300, 12000, 9800, 4300, 15200,
         7600, 11100, 10050, 3200, 10020, 8800, 13400]
```

Write `steps.py` that uses **loops** (not only built-ins) to print:

1. the total number of steps;
2. the average per day, rounded to a whole number;
3. how many days reached the goal of 10,000 steps;
4. the best day: its step count and its day number (1 to 14);
5. the first day number with fewer than 5,000 steps, or a message if there was none;
6. **bonus:** the longest run of consecutive days at or above 10,000 steps.

You may use `len()`, but calculate the total, the best day and the counts with your own loops.

## What to hand in

Your `steps.py` and its output.

## How it's graded

| Criterion | Points |
| --- | --- |
| Total and average correct, using a loop | 4 |
| Goal days counted correctly | 3 |
| Best day value and day number correct | 3 |
| First low day found with a search loop | 3 |
| Clear output and variable names | 2 |

## Hints

Expected results: total 130,420 steps; average 9,316; 7 goal days; best day 7 with 15,200 steps; first day under 5,000 is day 6. The bonus answer is 2 (days 9 and 10).
