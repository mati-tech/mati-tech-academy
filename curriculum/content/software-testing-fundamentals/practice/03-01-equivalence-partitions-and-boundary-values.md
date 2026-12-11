---
title: Design tests from a requirement
kind: homework
submit: text
points: 20
minutes: 45
---

## Task

An online shop has this rule for delivery:

> Orders under 1000 rubles can't be placed. Orders from 1000 to 2999 rubles pay 350 rubles delivery. Orders from 3000 to 9999 rubles pay 150 rubles. Orders of 10000 rubles or more have free delivery. Totals are whole rubles. The function `delivery_cost(total)` returns the delivery cost, or raises `ValueError` for totals that can't be ordered.

And here is the implementation you've been given:

```python
def delivery_cost(total):
    if total < 1000:
        raise ValueError("minimum order is 1000 rubles")
    if total < 3000:
        return 350
    if total <= 10000:
        return 150
    return 0
```

1. **Before running anything**, write a table of the equivalence partitions (valid and invalid) with one representative value each.
2. Write a table of the **2-value boundary values** and the expected result for each.
3. Turn your tables into parametrized pytest tests: one test for the valid totals and one for the invalid ones.
4. Run the tests. Report any failures, explain the bug in one sentence, and fix the code.
5. Error guessing: write one more test for an input the requirement doesn't mention but a real system might receive (for example a negative total or `None`), and say what you think should happen.

## What to hand in

Your two tables, your test file, the pytest output before and after the fix, the bug explanation and your error-guessing test with a sentence on it, as text.

## How it's graded

| Criterion | Points |
| --- | --- |
| Partitions complete (including the invalid one) and not overlapping | 4 |
| Boundary values correct: 999/1000, 2999/3000, 9999/10000 | 4 |
| Parametrized tests that follow the tables, valid and invalid separated | 4 |
| Bug found and explained (10000 is charged 150 instead of free) and fixed | 5 |
| A sensible error-guessing test with a reasoned expectation | 3 |
