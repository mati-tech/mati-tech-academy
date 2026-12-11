---
title: Equivalence partitions and boundary values
module: 3
position: 1
minutes: 30
objectives:
  - Divide inputs into valid and invalid equivalence partitions
  - Choose boundary values with 2-value and 3-value boundary value analysis
  - Turn a written rule into a table of test cases
  - Explain why tests in the middle of a range miss off-by-one bugs
skills: [test-design]
sources:
  - title: "ISTQB Certified Tester Foundation Level (CTFL) v4.0: black-box test techniques"
    url: https://istqb.org/certifications/certified-tester-foundation-level-ctfl-v4-0/
  - title: "pytest: How to parametrize fixtures and test functions"
    url: https://docs.pytest.org/en/stable/how-to/parametrize.html
---

## Why this matters

Exhaustive testing is impossible (lesson 1.1), so every tester faces the same question: **which** few values should I test? Picking "a few numbers that come to mind" usually means testing the comfortable middle of each range, where bugs rarely are. Two simple techniques, used by testers everywhere and taught in the ISTQB Foundation syllabus, give a better answer: **equivalence partitioning** and **boundary value analysis**. Both are **black-box** techniques: you design tests from the requirement, without looking at the code.

## The requirement

A museum's ticket prices, in rubles:

| Age | Price |
| --- | --- |
| 0–6 | free |
| 7–17 | 150 |
| 18–64 | 300 |
| 65–120 | 200 |
| below 0 or above 120 | refused as invalid |

## Equivalence partitioning

An **equivalence partition** (or equivalence class) is a group of inputs that the software should treat **the same way**. If the code handles one value from a partition correctly, it very likely handles the others correctly too, so one test per partition is the minimum.

Partitions for `age`:

| Partition | Values | Valid? | One representative |
| --- | --- | --- | --- |
| Too young | below 0 | invalid | −5 |
| Free | 0–6 | valid | 3 |
| Child | 7–17 | valid | 10 |
| Adult | 18–64 | valid | 30 |
| Senior | 65–120 | valid | 70 |
| Too old | above 120 | invalid | 150 |

Partitions must not overlap, and together they must cover every possible input, including the invalid ones. Invalid partitions are easy to forget, and they're where crashes and security problems live.

Six tests cover all six partitions. That's already better than random values. But it's not enough, as you'll see.

## Boundary value analysis

Developers rarely get the middle of a range wrong. They get the **edges** wrong: `<` instead of `<=`, `17` instead of `18`, a range that starts at 1 instead of 0. These **off-by-one errors** are among the most common bugs in software.

**Boundary value analysis** (BVA) tests the values at the edges of each partition. A **boundary value** is the smallest or largest value in an ordered partition.

The ISTQB syllabus describes two versions:

- **2-value BVA:** for each boundary, test the boundary value and its closest neighbour in the next partition. For the boundary between child and adult: 17 and 18.
- **3-value BVA:** test the boundary value and **both** its neighbours: 16, 17 and 18 for the top of the child range. It's more thorough, and catches some bugs 2-value BVA misses, such as a range written as `age == 17` where `age <= 17` was meant.

For our ticket rules, 2-value BVA gives these values:

| Boundary | Values to test |
| --- | --- |
| invalid / free | −1, 0 |
| free / child | 6, 7 |
| child / adult | 17, 18 |
| adult / senior | 64, 65 |
| senior / invalid | 120, 121 |

That's 10 values, and together they also cover every partition.

## From the table to tests

Here's an implementation with a bug in it. Can you spot it before running the tests?

```python
def ticket_price(age):
    """Price in rubles for a museum ticket."""
    if age < 0 or age > 120:
        raise ValueError("age must be between 0 and 120")
    if age <= 6:
        return 0
    if age < 17:
        return 150
    if age <= 64:
        return 300
    return 200
```

First, the kind of test many people write: one "typical" value per range.

```python
from tickets import ticket_price


def test_typical_ages():
    assert ticket_price(3) == 0
    assert ticket_price(10) == 150
    assert ticket_price(30) == 300
    assert ticket_price(70) == 200
```

```text
$ pytest -q test_middle.py
.                                                                        [100%]
1 passed in 0.00s
```

It passes. Now the boundary values, as two parametrized tests:

```python
import pytest

from tickets import ticket_price


@pytest.mark.parametrize("age, price", [
    (0, 0), (6, 0),        # free: 0-6
    (7, 150), (17, 150),   # child: 7-17
    (18, 300), (64, 300),  # adult: 18-64
    (65, 200), (120, 200), # senior: 65-120
])
def test_price_at_boundaries(age, price):
    assert ticket_price(age) == price


@pytest.mark.parametrize("age", [-1, 121])
def test_invalid_age_raises(age):
    with pytest.raises(ValueError):
        ticket_price(age)
```

```text
$ pytest
...
test_tickets.py ...F......                                               [100%]

=================================== FAILURES ===================================
_______________________ test_price_at_boundaries[17-150] _______________________

age = 17, price = 150
...
>       assert ticket_price(age) == price
E       assert 300 == 150
E        +  where 300 = ticket_price(17)
...
========================= 1 failed, 9 passed in 0.02s ==========================
```

The code says `age < 17` where the rule says "7–17". A 17-year-old pays the adult price. The typical-value test could never find this; the boundary test found it immediately. After changing `<` to `<=`, all 10 tests pass.

## Other inputs have partitions too

Partitions aren't only for numbers:

- **Text length:** a username of 3–20 characters gives partitions "too short" (0–2), "valid" (3–20) and "too long" (21+), with boundaries 2/3 and 20/21. Don't forget the empty string.
- **Sets of options:** a payment method of `card`, `cash` or `transfer`: one partition per option, plus "anything else" as invalid.
- **Dates:** "orders placed before 1 March get the old price": test the last day of February and 1 March, and think about 29 February in leap years.
- **Types:** if a function expects a number, what about `None` or `"12"`? Those are invalid partitions too.

## How many tests are enough?

These techniques give you a **systematic minimum**, not a maximum. Add tests where risk is high, where bugs were found before (defects cluster, lesson 1.1), and for anything your experience says is fragile. Testers call that last approach **error guessing**: designing tests from knowledge of typical mistakes, such as empty input, zero, negative numbers, very long text, or special characters.

## Common mistakes

- **Only testing the middle of ranges.** It's comfortable and finds almost nothing. Test the edges.
- **Forgetting invalid partitions.** Ask "what if the input is negative, empty, too long or the wrong type?" for every input.
- **Fuzzy requirements.** "Children under 18" and "children up to 18": is 18 a child? If the requirement doesn't say, **ask** before writing the test. Finding that ambiguity is a valuable result in itself.
- **Overlapping partitions.** If 17 seems to belong to two partitions, the rule (or your table) is unclear.

## Try it

A delivery service charges by parcel weight: up to 1 kg (inclusive) costs 300 rubles, over 1 kg and up to 5 kg costs 500, over 5 kg and up to 20 kg costs 900. Weights of 0 or less, or over 20 kg, are refused. Weights are given in whole grams.

1. List the partitions.
2. List the 2-value boundary values, in grams.

Possible answers:

1. Invalid: 0 g or less. Valid: 1–1000 g (300). Valid: 1001–5000 g (500). Valid: 5001–20000 g (900). Invalid: over 20000 g.
2. 0 and 1; 1000 and 1001; 5000 and 5001; 20000 and 20001. That's eight tests, with 0 and 20001 expecting a refusal.

## Summary

- An equivalence partition is a group of inputs the software should treat the same; test at least one value from every valid and invalid partition.
- Bugs cluster at the edges of partitions; boundary value analysis tests them. 2-value BVA tests each boundary and its neighbour; 3-value BVA tests both neighbours.
- Write the partitions and boundaries as a table, then turn the table into parametrized tests.
- Unclear boundaries in a requirement are a finding: ask, don't guess.

## Key terms

- **Black-box testing:** Designing tests from the requirements, without looking at the code.
- **Equivalence partition:** A set of inputs expected to be processed the same way.
- **Boundary value:** The smallest or largest value of an ordered partition.
- **Boundary value analysis (BVA):** Testing the values at and next to partition boundaries.
- **Off-by-one error:** A bug where a limit is wrong by one, such as `<` instead of `<=`.
- **Error guessing:** Designing tests from experience of common mistakes.
